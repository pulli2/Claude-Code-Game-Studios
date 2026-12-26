// Terrain3D 1.1.0, Copyright © 2023-2026 Cory Petkovsek, Roope Palmroos, and Contributors, MIT-Lizenz (addons/terrain_3d/LICENSE.txt).
// Von Terrain3D erzeugt mit: Projektion an Steilwänden, zwei Maßstäbe, kein Gelände außerhalb der Gebiete.
// Geändert: Zugriffe auf _region_map und _region_locations bleiben in den Feldgrenzen. Das Original liest außerhalb der Gebiete
// daneben, damit stürzt der Software-Treiber ab, mit dem die Prüfbilder entstehen.
shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx, skip_vertex_transform;

group_uniforms private;
uniform vec3 _target_pos = vec3(0.f);
uniform float _mesh_size = 48.f;
uniform float _subdiv = 1.f;
uniform float _tessellation_level = 0.f;
uniform uint _background_mode = 1u; 
uniform uint _mouse_layer = 0x80000000u; 
uniform float _vertex_spacing = 1.0;
uniform float _vertex_density = 1.0; 
uniform float _region_size = 1024.0;
uniform float _region_texel_size = 0.0009765625; 
uniform int _region_map_size = 32;
uniform int _region_map[1024];
uniform vec2 _region_locations[1024];

uniform float _texture_normal_depth_array[32];
uniform float _texture_ao_strength_array[32];
uniform float _texture_ao_affect_array[32];
uniform float _texture_roughness_mod_array[32];
uniform float _texture_uv_scale_array[32];
uniform vec2 _texture_detile_array[32];
uniform vec4 _texture_color_array[32];
uniform highp sampler2DArray _height_maps : repeat_disable;
uniform highp sampler2DArray _control_maps : repeat_disable;

uniform highp sampler2DArray _color_maps : source_color,  filter_linear_mipmap_anisotropic , repeat_disable;
uniform highp sampler2DArray _texture_array_albedo : source_color,  filter_linear_mipmap_anisotropic , repeat_enable;
uniform highp sampler2DArray _texture_array_normal : hint_normal,  filter_linear_mipmap_anisotropic , repeat_enable;
uniform vec3 _light_direction = vec3(0., 0., 0);
uniform vec3 _light_color : source_color = vec3(1.0, 1.0, .735);
group_uniforms;

group_uniforms general_uniforms;
uniform bool flat_terrain_normals = false;
uniform float distant_normal_scale : hint_range(1.0, 10.0, 0.1) = 2.0;
uniform float blend_sharpness : hint_range(0, 1) = 0.5;
group_uniforms;

group_uniforms dual_scaling;
uniform int dual_scale_texture : hint_range(0,31) = 0;
uniform float dual_scale_reduction : hint_range(0.001,1) = 0.3;
uniform float tri_scale_reduction : hint_range(0.001,1) = 0.3;
uniform float dual_scale_far : hint_range(0,1000) = 170.0;
uniform float dual_scale_near : hint_range(0,1000) = 100.0;
group_uniforms;

group_uniforms mipmaps;
uniform float bias_distance : hint_range(0.0, 16384.0, 0.1) = 512.0;
uniform float mipmap_bias : hint_range(0.5, 1.5, 0.01) = 1.0;
uniform float depth_blur : hint_range(0.0, 35.0, 0.1) = 0.0;
group_uniforms;

struct material {
 vec4 albedo_height;
 vec4 normal_rough;
 float normal_map_depth;
 float ao;
 float ao_affect;
 float total_weight;
};

// Pistenkarte aus tools/ski_plan.py: r = gewalzt, g = Abstand von der Pistenmitte in m, b = Weg entlang der Piste in m
uniform sampler2D t_piste : filter_linear, repeat_disable;
uniform sampler2D t_tritt : filter_linear_mipmap_anisotropic, repeat_enable; // Trittspuren als Höhenbild
uniform float piste_an = 0.0;
uniform vec3 stadt_ton = vec3(1.0); // Feinabgleich zum Boden der jeweiligen Szene
uniform float stadt_ab = -1e9; // Welt x der Stadtgrenze: am Fuß der Berge gleichen die Wiesen dem Grün des Straßennetzes
varying vec3 v_vertex;
varying float v_vertex_xz_dist;
varying vec3 v_camera_pos;

ivec3 get_index_coord(const vec2 uv) {
 vec2 r_uv = round(uv);
 ivec2 pos = ivec2(floor(r_uv * _region_texel_size)) + (_region_map_size / 2);
 int bounds = int(uint(pos.x | pos.y) < uint(_region_map_size));
 int map_val = _region_map[clamp(pos.y * _region_map_size + pos.x, 0, 1023)];
 int raw_index = map_val - 1;
 
 int is_region = bounds * int(raw_index >= 0) * int(raw_index <  1024 );
 
 int is_dummy = bounds * int(map_val < 0);
 int layer_index = is_region * raw_index
 + is_dummy * (map_val - 1)
 - (1 - is_region - is_dummy);
 return ivec3(ivec2(mod(r_uv, _region_size)), layer_index);
}

vec3 get_index_uv(const vec2 uv2) {
 ivec2 pos = ivec2(floor(uv2)) + (_region_map_size / 2);
 int bounds = int(uint(pos.x | pos.y) < uint(_region_map_size));
 int map_val = _region_map[clamp(pos.y * _region_map_size + pos.x, 0, 1023)];
 int raw_index = map_val - 1;
 int is_region = bounds * int(raw_index >= 0) * int(raw_index <  1024 );
 int is_dummy = bounds * int(map_val < 0);
 int layer_index = is_region * raw_index
 + is_dummy * (map_val - 1)
 - (1 - is_region - is_dummy);
 return vec3(uv2 - _region_locations[max(layer_index, 0)], float(layer_index));
}

float interpolated_height(vec2 pos) {
 const vec2 offsets = vec2(0, 1);
 vec2 index_id = floor(pos);
 ivec3 index[4];
 index[0] = get_index_coord(index_id + offsets.xy);
 index[1] = get_index_coord(index_id + offsets.yy);
 index[2] = get_index_coord(index_id + offsets.yx);
 index[3] = get_index_coord(index_id + offsets.xx);
 float h0 = texelFetch(_height_maps, index[0], 0).r;
 float h1 = texelFetch(_height_maps, index[1], 0).r;
 float h2 = texelFetch(_height_maps, index[2], 0).r;
 float h3 = texelFetch(_height_maps, index[3], 0).r;
 vec2 f = fract(pos);
 vec2 i = 1.0 - f;
 vec4 w = vec4(i.x * f.y, f.x * f.y, f.x * i.y, i.x * i.y);
 float h = h0 * w[0] + h1 * w[1] + h2 * w[2] + h3 * w[3];
 return h;
}

bool is_none_bg(const vec2 uv) {
 ivec4 regions = ivec4(
 get_index_coord(uv - vec2(0.5, 0.0)).z,
 get_index_coord(uv - vec2(0.0, 0.5)).z,
 get_index_coord(uv + vec2(1.0, 0.0)).z,
 get_index_coord(uv + vec2(0.0, 1.0)).z);
 return any(equal(regions, ivec4(-1)));
}

void vertex() {
 
 v_camera_pos = MAIN_CAM_INV_VIEW_MATRIX[3].xyz;

 
 v_vertex = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;

 
 v_vertex_xz_dist = length(v_vertex.xz - _target_pos.xz);

 
 float scale = MODEL_MATRIX[0][0];
 float inv_scale = 1.0 / scale;
 float max_xz = max(abs(v_vertex.x - _target_pos.x), abs(v_vertex.z - _target_pos.z));
 float vertex_lerp = smoothstep(0.0, 1.0, (max_xz * inv_scale - _mesh_size - 4.0) / (_mesh_size - 4.0));
 vec2 vertex_fract = fract(VERTEX.xz * 0.5) * 2.0;
 
 vec2 shift = (scale < _vertex_spacing / _subdiv + 1e-6) ? 
 
 mix(vertex_fract, vec2(vertex_fract.x, -vertex_fract.y),
 round(fract(round(mod(v_vertex.z * inv_scale, 4.0)) *
 round(mod(v_vertex.x * inv_scale, 4.0)) * 0.25))) :
 
 vertex_fract * round((fract(v_vertex.xz * 0.25 * inv_scale) - 0.5) * 4.0);
 vec2 start_pos = v_vertex.xz * _vertex_density;
 vec2 end_pos = (v_vertex.xz - shift * scale) * _vertex_density;
 v_vertex.xz -= shift * scale * vertex_lerp;

 
 UV = v_vertex.xz * _vertex_density;

 
 UV2 = fma(UV, vec2(_region_texel_size), vec2(0.5 * _region_texel_size));

 
 ivec3 v_region = get_index_coord(start_pos);
 uint control = floatBitsToUint(texelFetch(_control_maps, v_region, 0)).r;
 bool hole =  bool(control >>2u & 0x1u) ;

 vec3 displacement = vec3(0.);
 
 if ( !(CAMERA_VISIBLE_LAYERS == _mouse_layer) && (hole
 || (_background_mode == 0u && is_none_bg(UV))
 )){
 v_vertex.x = 0. / 0.;
 } else {
 
 float h;
 
 
 if (scale < _vertex_spacing) {
 h = interpolated_height(UV);
 } else {
 ivec3 coord_a = get_index_coord(start_pos);
 ivec3 coord_b = get_index_coord(end_pos);
 h = mix(texelFetch(_height_maps, coord_a, 0).r, texelFetch(_height_maps, coord_b, 0).r, vertex_lerp);
 }

 v_vertex.y = h;
 }

 
 
 VERTEX = (VIEW_MATRIX * vec4(v_vertex + displacement, 1.0)).xyz;
 NORMAL = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
 BINORMAL = normalize((MODELVIEW_MATRIX * vec4(BINORMAL, 0.0)).xyz);
 TANGENT = normalize((MODELVIEW_MATRIX * vec4(TANGENT, 0.0)).xyz);
}

float random(in vec2 xy) {
 return fract(sin(dot(xy, vec2(12.9898, 78.233))) * 43758.5453);
}

vec2 rotate_vec2(const vec2 v, const vec2 cs) {
 return vec2(fma(cs.x, v.x, cs.y * v.y), fma(cs.x, v.y, -cs.y * v.x));
}

void accumulate_material(vec3 base_ddx, vec3 base_ddy, const mat3 TNB, const float weight, const ivec3 index,
 const uint control, const vec2 texture_weight, const ivec2 texture_id, const vec3 i_normal,
 float h, inout material mat) {

 
 vec3 i_vertex = v_vertex;

 
 float control_scale =  (0.9 - float(((control >>7u & 0x7u) + 3u) % 8u + 1u) * 0.1) ;
 base_ddx *= control_scale;
 base_ddy *= control_scale;
 i_vertex *= control_scale;
 h *= control_scale;

 
 vec2 i_pos = fma(_region_locations[max(index.z, 0)], vec2(_region_size), vec2(index.xy));
 i_pos *= _vertex_spacing * control_scale;

 
 vec2 i_uv = i_vertex.xz;
 vec4 i_dd = vec4(base_ddx.xz, base_ddy.xz);
 mat2 p_align = mat2(1.);
 if (i_normal.y <= 0.7071067811865475) { 
 
 p_align = mat2(vec2(i_normal.z, -i_normal.x), vec2(i_normal.x, i_normal.z));
 
 vec2 xz = round(normalize(-i_normal.xz) * 1.3065629648763765); 
 xz *= abs(xz.x) + abs(xz.y) > 1.5 ? 0.7071067811865475 : 1.0; 
 xz = vec2(-xz.y, xz.x);
 i_pos = floor(vec2(dot(i_pos, xz), -h));
 i_uv = vec2(dot(i_vertex.xz, xz), -i_vertex.y);
 
 i_dd.xy = vec2(dot(base_ddx.xz, xz), -base_ddx.y);
 i_dd.zw = vec2(dot(base_ddy.xz, xz), -base_ddy.y);
 
 }

 
 float c_angle =  float(control >>10u & 0xFu) *  -0.392699081698724  ;
 vec2 c_cs_angle = vec2(cos(c_angle), sin(c_angle));
 i_uv = rotate_vec2(i_uv, c_cs_angle);
 i_pos = rotate_vec2(i_pos, c_cs_angle);

 
 float world_normal = 1.;
 
 
 
 float blend =  float(control >>14u & 0xFFu) *  0.003921568627450  ; 
 float sharpness = fma(60., blend_sharpness, 4.);

 
 float far_factor = clamp(smoothstep(dual_scale_near, dual_scale_far, length(v_vertex - v_camera_pos)), 0.0, 1.0);
 vec4 far_alb = vec4(0.);
 vec4 far_nrm = vec4(0.);
 float far_ao = 1.0;
 if (far_factor > 0. && any(equal(texture_id, ivec2(dual_scale_texture)))) {
 float far_scale = _texture_uv_scale_array[dual_scale_texture] * dual_scale_reduction;
 if (index.z < 0) {
 far_scale *= tri_scale_reduction;
 }
 vec4 far_dd = i_dd * far_scale;

 
 vec2 uv_center = floor(fma(i_pos, vec2(far_scale), vec2(0.5)));
 vec2 far_detile = fma(random(uv_center), 2.0, -1.0) * _texture_detile_array[dual_scale_texture] * TAU;
 vec2 far_cs_angle = vec2(cos(far_detile.x), sin(far_detile.x));
 
 vec2 far_uv = rotate_vec2(fma(i_uv, vec2(far_scale), -uv_center), far_cs_angle) + uv_center + far_detile.y - 0.5;
 
 
 far_cs_angle = vec2(
 fma(far_cs_angle.x, c_cs_angle.x, -far_cs_angle.y * c_cs_angle.y),
 fma(far_cs_angle.y, c_cs_angle.x, far_cs_angle.x * c_cs_angle.y));
 
 far_dd.xy = rotate_vec2(far_dd.xy, far_cs_angle);
 far_dd.zw = rotate_vec2(far_dd.zw, far_cs_angle);

 far_alb = textureGrad(_texture_array_albedo, vec3(far_uv, float(dual_scale_texture)), far_dd.xy, far_dd.zw);
 far_nrm = textureGrad(_texture_array_normal, vec3(far_uv, float(dual_scale_texture)), far_dd.xy, far_dd.zw);
 far_alb.rgb *= _texture_color_array[dual_scale_texture].rgb;
 far_nrm.a = clamp(far_nrm.a + _texture_roughness_mod_array[dual_scale_texture], 0., 1.);
 
 far_nrm.xyz = fma(far_nrm.xzy, vec3(2.0), vec3(-1.0));
 far_ao = length(far_nrm.xyz) * 2.0 - 1.0;
 far_ao = mix(far_ao * far_ao * _texture_ao_strength_array[dual_scale_texture] + 1.0 - _texture_ao_strength_array[dual_scale_texture], 1.0, far_alb.a * far_alb.a);
 far_nrm.xyz = normalize(far_nrm.xyz);
 far_nrm.xz = rotate_vec2(far_nrm.xz, far_cs_angle) * p_align;
 
 
 if (far_factor == 1.0) {
 float id_w = texture_id[0] == dual_scale_texture ? texture_weight[0] : texture_weight[1];
 float id_weight = exp2(sharpness * log2(weight + id_w + far_alb.a)) * weight;
 world_normal =  fma(TNB[0], vec3(far_nrm.x), fma(TNB[2], vec3(far_nrm.z), TNB[1] * vec3(far_nrm.y))) .y;
 mat.albedo_height = fma(far_alb, vec4(id_weight), mat.albedo_height);
 mat.normal_rough = fma(far_nrm, vec4(id_weight), mat.normal_rough);
 mat.normal_map_depth = fma(_texture_normal_depth_array[dual_scale_texture], id_weight, mat.normal_map_depth);
 mat.ao = fma(far_ao, id_weight, mat.ao);
 mat.ao_affect = fma(_texture_ao_affect_array[dual_scale_texture], id_weight, mat.ao_affect);
 mat.total_weight += id_weight;
 }
 }

 
 if (blend < 1.0 
 && !(far_factor == 1.0 && texture_id[0] == dual_scale_texture)
 ) {
 int id = texture_id[0];
 float id_w = texture_weight[0];
 float id_scale = _texture_uv_scale_array[id];
 vec4 id_dd = i_dd * id_scale;

 
 vec2 uv_center = floor(fma(i_pos, vec2(id_scale), vec2(0.5)));
 vec2 id_detile = fma(random(uv_center), 2.0, -1.0) * _texture_detile_array[id] * TAU;
 vec2 id_cs_angle = vec2(cos(id_detile.x), sin(id_detile.x));
 
 vec2 id_uv = rotate_vec2(fma(i_uv, vec2(id_scale), -uv_center), id_cs_angle) + uv_center + id_detile.y - 0.5;
 
 
 id_cs_angle = vec2(
 fma(id_cs_angle.x, c_cs_angle.x, -id_cs_angle.y * c_cs_angle.y),
 fma(id_cs_angle.y, c_cs_angle.x, id_cs_angle.x * c_cs_angle.y));
 
 id_dd.xy = rotate_vec2(id_dd.xy, id_cs_angle);
 id_dd.zw = rotate_vec2(id_dd.zw, id_cs_angle);

 vec4 alb = textureGrad(_texture_array_albedo, vec3(id_uv, float(id)), id_dd.xy, id_dd.zw);
 vec4 nrm = textureGrad(_texture_array_normal, vec3(id_uv, float(id)), id_dd.xy, id_dd.zw);
 alb.rgb *= _texture_color_array[id].rgb;
 nrm.a = clamp(nrm.a + _texture_roughness_mod_array[id], 0., 1.);
 
 nrm.xyz = fma(nrm.xzy, vec3(2.0), vec3(-1.0));
 float ao = length(nrm.xyz) * 2.0 - 1.0;
 ao = mix(ao * ao * _texture_ao_strength_array[id] + 1.0 - _texture_ao_strength_array[id], 1.0, alb.a * alb.a);
 nrm.xyz = normalize(nrm.xyz);
 nrm.xz = rotate_vec2(nrm.xz, id_cs_angle) * p_align;

 
 if (id == dual_scale_texture && far_factor > 0.) {
 alb = mix(alb, far_alb, far_factor);
 nrm = mix(nrm, far_nrm, far_factor);
 ao = mix(ao, far_ao, far_factor);
 world_normal = mix(world_normal, 1.0, far_factor);
 }
 world_normal =  fma(TNB[0], vec3(nrm.x), fma(TNB[2], vec3(nrm.z), TNB[1] * vec3(nrm.y))) .y;

 float id_weight = exp2(sharpness * log2(weight + id_w + alb.a)) * weight;
 mat.albedo_height = fma(alb, vec4(id_weight), mat.albedo_height);
 mat.normal_rough = fma(nrm, vec4(id_weight), mat.normal_rough);
 mat.normal_map_depth = fma(_texture_normal_depth_array[id], id_weight, mat.normal_map_depth);
 mat.ao = fma(ao, id_weight, mat.ao);
 mat.ao_affect = fma(_texture_ao_affect_array[id], id_weight, mat.ao_affect);
 mat.total_weight += id_weight;
 }

 
 if (blend > 0.0 && texture_id[1] != texture_id[0]
 && !(far_factor == 1.0 && texture_id[1] == dual_scale_texture)
 ) {
 int id = texture_id[1];
 float id_w = texture_weight[1];
 float id_scale = _texture_uv_scale_array[id];
 vec4 id_dd = i_dd * id_scale;

 
 vec2 uv_center = floor(fma(i_pos, vec2(id_scale), vec2(0.5)));
 vec2 id_detile = fma(random(uv_center), 2.0, -1.0) * _texture_detile_array[id] * TAU;
 vec2 id_cs_angle = vec2(cos(id_detile.x), sin(id_detile.x));
 
 vec2 id_uv = rotate_vec2(fma(i_uv, vec2(id_scale), -uv_center), id_cs_angle) + uv_center + id_detile.y - 0.5;
 
 
 id_cs_angle = vec2(
 fma(id_cs_angle.x, c_cs_angle.x, -id_cs_angle.y * c_cs_angle.y),
 fma(id_cs_angle.y, c_cs_angle.x, id_cs_angle.x * c_cs_angle.y));
 
 id_dd.xy = rotate_vec2(id_dd.xy, id_cs_angle);
 id_dd.zw = rotate_vec2(id_dd.zw, id_cs_angle);

 vec4 alb = textureGrad(_texture_array_albedo, vec3(id_uv, float(id)), id_dd.xy, id_dd.zw);
 vec4 nrm = textureGrad(_texture_array_normal, vec3(id_uv, float(id)), id_dd.xy, id_dd.zw);
 alb.rgb *= _texture_color_array[id].rgb;
 nrm.a = clamp(nrm.a + _texture_roughness_mod_array[id], 0., 1.);
 
 nrm.xyz = fma(nrm.xzy, vec3(2.0), vec3(-1.0));
 float ao = length(nrm.xyz) * 2.0 - 1.0;
 ao = mix(ao * ao * _texture_ao_strength_array[id] + 1.0 - _texture_ao_strength_array[id], 1.0, alb.a * alb.a);
 nrm.xyz = normalize(nrm.xyz);
 nrm.xz = rotate_vec2(nrm.xz, id_cs_angle) * p_align;

 
 if (id == dual_scale_texture && far_factor > 0.) {
 alb = mix(alb, far_alb, far_factor);
 nrm = mix(nrm, far_nrm, far_factor);
 ao = mix(ao, far_ao, far_factor);
 world_normal = mix(world_normal, 1.0, far_factor);
 }
 float id_weight = exp2(sharpness * log2(weight + id_w + alb.a * clamp(world_normal, 0., 1.))) * weight;
 mat.albedo_height = fma(alb, vec4(id_weight), mat.albedo_height);
 mat.normal_rough = fma(nrm, vec4(id_weight), mat.normal_rough);
 mat.normal_map_depth = fma(_texture_normal_depth_array[id], id_weight, mat.normal_map_depth);
 mat.ao = fma(ao, id_weight, mat.ao);
 mat.ao_affect = fma(_texture_ao_affect_array[id], id_weight, mat.ao_affect);
 mat.total_weight += id_weight;
 }
}

float get_height(const ivec3 index, const vec2 index_id, const vec2 offset) {
 float height = texelFetch(_height_maps, index, 0).r;
 return height;
}

float get_height(const vec2 index_id, const vec2 offset) {
 return get_height(get_index_coord(index_id + offset), index_id, offset);
}

void fragment() {
 
 vec2 uv = UV;
 vec2 uv2 = UV2;
 
 
 vec3 region_uv = get_index_uv(uv2);
 const vec3 offsets = vec3(0, 1, 2);
 vec2 index_id = floor(uv);
 vec2 weight = min(fract(uv), 1.0 - 1e-7);
 vec2 invert = 1.0 - weight;
 vec4 weights = vec4(
 invert.x * weight.y, 
 weight.x * weight.y, 
 weight.x * invert.y, 
 invert.x * invert.y 
 );

 ivec3 index[4];
 
 
 
 
 
 
 index[3] = get_index_coord(index_id + offsets.xx); 
 bool idx_fast = index[3].z >= 0 && max(index[3].x, index[3].y) < int(_region_size) - 2;
 if (idx_fast) {
 index[0] = index[3] + ivec3(0, 1, 0); 
 index[1] = index[3] + ivec3(1, 1, 0); 
 index[2] = index[3] + ivec3(1, 0, 0); 
 } else {
 index[0] = get_index_coord(index_id + offsets.xy);
 index[1] = get_index_coord(index_id + offsets.yy);
 index[2] = get_index_coord(index_id + offsets.yx);
 }
 
 vec3 base_ddx = dFdxCoarse(v_vertex);
 vec3 base_ddy = dFdyCoarse(v_vertex);
 
 
 float region_mip = log2(max(length(base_ddx.xz), length(base_ddy.xz)) * _vertex_density);
 bool bilerp = region_mip < 4.0 && any(greaterThan(ivec4(index[0].z, index[1].z, index[2].z, index[3].z), ivec4(-1)));

 
 vec3 index_normal[4];
 float h[4];
 
 float u = 0.0;
 float v = 0.0;

 h[3] = get_height(index[3], index_id, offsets.xx); 
 h[2] = get_height(index[2], index_id, offsets.yx); 
 h[0] = get_height(index[0], index_id, offsets.xy); 
 index_normal[3] = normalize(vec3(h[3] - h[2] + u, _vertex_spacing, h[3] - h[0] + v));

 
 vec3 w_normal = index_normal[3];

 
 float bias = mix(mipmap_bias,
 depth_blur + 1.,
 smoothstep(0.0, 1.0, (v_vertex_xz_dist - bias_distance) *  0.0009765625 ));
 base_ddx *= bias;
 base_ddy *= bias;

 
 vec4 color_map = region_uv.z > -1.0 ? textureLod(_color_maps, region_uv, region_mip) :  vec4(1.0, 1.0, 1.0, 0.5) ;

 
 if (bilerp) {
 
 vec4 col_map[4];
 col_map[3] = index[3].z > -1 ? texelFetch(_color_maps, index[3], 0) :  vec4(1.0, 1.0, 1.0, 0.5) ;
 
 col_map[0] = index[0].z > -1 ? texelFetch(_color_maps, index[0], 0) :  vec4(1.0, 1.0, 1.0, 0.5) ;
 col_map[1] = index[1].z > -1 ? texelFetch(_color_maps, index[1], 0) :  vec4(1.0, 1.0, 1.0, 0.5) ;
 col_map[2] = index[2].z > -1 ? texelFetch(_color_maps, index[2], 0) :  vec4(1.0, 1.0, 1.0, 0.5) ;

 color_map =
 col_map[0] * weights[0] +
 col_map[1] * weights[1] +
 col_map[2] * weights[2] +
 col_map[3] * weights[3] ;
 

 
 
 
 
 h[1] = get_height(index[1], index_id, offsets.yy); 

 ivec3 i4, i5, i6, i7;
 if (idx_fast) {
 i4 = index[3] + ivec3(1, 2, 0); 
 i5 = index[3] + ivec3(2, 1, 0); 
 i6 = index[3] + ivec3(2, 0, 0); 
 i7 = index[3] + ivec3(0, 2, 0); 
 } else {
 i4 = get_index_coord(index_id + offsets.yz);
 i5 = get_index_coord(index_id + offsets.zy);
 i6 = get_index_coord(index_id + offsets.zx);
 i7 = get_index_coord(index_id + offsets.xz);
 }

 float h_4 = get_height(i4, index_id, offsets.yz);
 float h_5 = get_height(i5, index_id, offsets.zy);
 float h_6 = get_height(i6, index_id, offsets.zx);
 float h_7 = get_height(i7, index_id, offsets.xz);

 
 index_normal[0] = normalize(vec3(h[0] - h[1] + u, _vertex_spacing, h[0] - h_7 + v));
 index_normal[1] = normalize(vec3(h[1] - h_5 + u, _vertex_spacing, h[1] - h_4 + v));
 index_normal[2] = normalize(vec3(h[2] - h_6 + u, _vertex_spacing, h[2] - h[1] + v));

 
 w_normal =
 index_normal[0] * weights[0] +
 index_normal[1] * weights[1] +
 index_normal[2] * weights[2] +
 index_normal[3] * weights[3] ;
 }

 vec3 w_tangent = normalize(cross(w_normal, vec3(0.0, 0.0, 1.0)));
 vec3 w_binormal = normalize(cross(w_normal, w_tangent));
 mat3 TNB = mat3(w_tangent, w_normal, w_binormal);

 
 if (flat_terrain_normals) {
 NORMAL = normalize(cross(dFdyCoarse(VERTEX), dFdxCoarse(VERTEX)));
 TANGENT = normalize(cross(NORMAL, VIEW_MATRIX[2].xyz));
 BINORMAL = normalize(cross(NORMAL, TANGENT));
 } else {
 NORMAL = mat3(VIEW_MATRIX) * w_normal;
 TANGENT = mat3(VIEW_MATRIX) * w_tangent;
 BINORMAL = mat3(VIEW_MATRIX) * w_binormal;
 }

 
 
 uvec4 control = uvec4(floatBitsToUint(texelFetch(_control_maps, index[3], 0).r));
 if (bilerp) {
 control = uvec4(
 floatBitsToUint(texelFetch(_control_maps, index[0], 0).r),
 floatBitsToUint(texelFetch(_control_maps, index[1], 0).r),
 floatBitsToUint(texelFetch(_control_maps, index[2], 0).r),
 control[3]);
 }

 
 
 
 ivec4 t_id[2] = {ivec4(control >> uvec4(27u) & uvec4(0x1Fu)),
 ivec4(control >> uvec4(22u) & uvec4(0x1Fu))};
 ivec2 texture_ids[4] = ivec2[4](
 ivec2(t_id[0].x, t_id[1].x),
 ivec2(t_id[0].y, t_id[1].y),
 ivec2(t_id[0].z, t_id[1].z),
 ivec2(t_id[0].w, t_id[1].w));

 
 vec4 weights_id_1 = vec4(control >> uvec4(14u) & uvec4(0xFFu)) *  0.003921568627450 ;
 vec4 weights_id_0 = 1.0 - weights_id_1;
 vec2 t_weights[4] = vec2[4](
 vec2(weights_id_0[0], weights_id_1[0]),
 vec2(weights_id_0[1], weights_id_1[1]),
 vec2(weights_id_0[2], weights_id_1[2]),
 vec2(weights_id_0[3], weights_id_1[3]));
 
 if (bilerp) {
 t_weights = {vec2(0), vec2(0), vec2(0), vec2(0)};
 weights_id_0 *= weights;
 weights_id_1 *= weights;
 for (int i = 0; i < 4; i++) {
 vec2 w_0 = vec2(weights_id_0[i]);
 vec2 w_1 = vec2(weights_id_1[i]);
 ivec2 id_0 = texture_ids[i].xx;
 ivec2 id_1 = texture_ids[i].yy;
 t_weights[0] += fma(w_0, vec2(equal(texture_ids[0], id_0)), w_1 * vec2(equal(texture_ids[0], id_1)));
 t_weights[1] += fma(w_0, vec2(equal(texture_ids[1], id_0)), w_1 * vec2(equal(texture_ids[1], id_1)));
 t_weights[2] += fma(w_0, vec2(equal(texture_ids[2], id_0)), w_1 * vec2(equal(texture_ids[2], id_1)));
 t_weights[3] += fma(w_0, vec2(equal(texture_ids[3], id_0)), w_1 * vec2(equal(texture_ids[3], id_1)));
 }
 }

 
 material mat = material(vec4(0.0), vec4(0.0), 0., 0., 0., 0.);

 
 accumulate_material(base_ddx, base_ddy, TNB, weights[3], index[3], control[3], t_weights[3],
 texture_ids[3], index_normal[3], h[3], mat);

 
 if (bilerp) {
 accumulate_material(base_ddx, base_ddy, TNB, weights[2], index[2], control[2], t_weights[2],
 texture_ids[2], index_normal[2], h[2], mat);
 accumulate_material(base_ddx, base_ddy, TNB, weights[1], index[1], control[1], t_weights[1],
 texture_ids[1], index_normal[1], h[1], mat);
 accumulate_material(base_ddx, base_ddy, TNB, weights[0], index[0], control[0], t_weights[0],
 texture_ids[0], index_normal[0], h[0], mat);
 }

 
 float weight_inv = 1.0 / max(mat.total_weight, 1e-8);
 mat.albedo_height *= weight_inv;
 mat.normal_rough *= weight_inv;
 mat.normal_map_depth *= weight_inv;
 mat.ao *= weight_inv;
 mat.ao_affect *= weight_inv;

 vec3 normal_map = fma(normalize(mat.normal_rough.xzy), vec3(0.5), vec3(0.5));
 float distant_normal_amplifier = clamp(max(length(base_ddx.xz), length(base_ddy.xz)), 1., distant_normal_scale);
 mat.normal_map_depth *= distant_normal_amplifier;

 
 
 float wetness = fma(color_map.a, -2., 1.);
 float roughness = clamp(mat.normal_rough.a - wetness, 0., 1.);
 
 
 float terrain_facing_light = clamp(dot(w_normal, normalize(_light_direction)), 0.0, 1.0);
 float specular = 1. - mat.normal_rough.a;
 specular *= mix(0.0, 1.0, terrain_facing_light);
 specular = clamp(specular + wetness, 0., 1.);

 
 ALBEDO = mat.albedo_height.rgb * color_map.rgb;
 ROUGHNESS = roughness;
 SPECULAR = specular;
 
 NORMAL_MAP = normal_map;
 NORMAL_MAP_DEPTH = mat.normal_map_depth;
 AO = clamp(mat.ao, 0., 1.);
 AO_LIGHT_AFFECT = mat.ao_affect;

	{
		float fuss = (1.0 - smoothstep(stadt_ab + 60.0, stadt_ab + 480.0, v_vertex.x)) * (1.0 - smoothstep(0.38, 0.55, ALBEDO.g));
		float fleck = texture(t_tritt, v_vertex.xz * 0.0017).r * 0.6 + texture(t_tritt, v_vertex.zx * 0.0061).r * 0.4;
		float streu = smoothstep(1.10, 1.35, ALBEDO.r / max(ALBEDO.g, 0.001)) * (1.0 - smoothstep(stadt_ab + 45.0, stadt_ab + 85.0, v_vertex.x + (fleck - 0.45) * 160.0));
		ALBEDO *= mix(vec3(1.0), vec3(1.30, 1.76, 1.77), streu * fuss); // Waldboden erst dort, wo auch Bäume stehen
		ALBEDO *= mix(vec3(1.0), mix(vec3(0.80, 1.06, 0.62), vec3(1.06, 1.16, 0.78), smoothstep(0.3, 0.6, fleck)) * stadt_ton, fuss);
	}

	// Skipisten: Rillen der Pistenraupe, Bahnkanten der Fräse und Schwungspuren (Karte in lokalen Metern des Skigebiets)
	if (piste_an > 0.5) {
		const vec2 GROSS = vec2(561.0, 1201.0);
		vec2 q = vec2(v_vertex.z + 1005.0, 3850.0 - v_vertex.x) + 0.5;
		if (q.x > 1.0 && q.y > 1.0 && q.x < GROSS.x - 1.0 && q.y < GROSS.y - 1.0) {
			vec4 p = textureLod(t_piste, q / GROSS, 0.0);
			if (p.a > 0.01) { // festgetretener Schnee mit Fußspuren und Trampelpfaden, an den Rändern lückig
				vec2 w = v_vertex.xz;
				float gross = texture(t_tritt, w * 0.013).r * 0.6 + texture(t_tritt, w * 0.047).r * 0.4;
				float decke = smoothstep(0.62, 0.80, p.a + gross * 0.45);
				const float K = 0.006;
				vec2 u = w * 0.19;
				float t0 = texture(t_tritt, u).r;
				vec2 dt = vec2(texture(t_tritt, u + vec2(K, 0.0)).r, texture(t_tritt, u + vec2(0.0, K)).r) - t0;
				float nah = 1.0 - smoothstep(0.02, 0.12, fwidth(w.x) + fwidth(w.y));
				vec3 weiss = mix(vec3(0.70, 0.745, 0.81), vec3(0.83, 0.86, 0.90), smoothstep(0.25, 0.65, t0)) * mix(0.93, 1.02, gross);
				ALBEDO = mix(ALBEDO, weiss, decke * 0.9);
				ROUGHNESS = mix(ROUGHNESS, 0.78, decke);
				NORMAL = normalize(NORMAL - mat3(VIEW_MATRIX) * vec3(dt.x, 0.0, dt.y) * 2.6 * decke * nah);
				NORMAL_MAP_DEPTH *= 1.0 - 0.5 * decke;
			}
			if (p.r > 0.01) {
				vec2 d = vec2(textureLod(t_piste, (q + vec2(1.0, 0.0)) / GROSS, 0.0).g, textureLod(t_piste, (q + vec2(0.0, 1.0)) / GROSS, 0.0).g) - p.g;
				d = normalize(d + vec2(1e-5));
				float bahn = p.g / 4.7;
				float nr = floor(bahn);
				float rille = p.g / 0.095;
				float scharf = 1.0 - smoothstep(0.18, 0.5, fwidth(rille));
				float kante = smoothstep(0.90, 1.0, abs(fract(bahn) * 2.0 - 1.0)) * (1.0 - smoothstep(0.15, 0.6, fwidth(p.g)));
				// Spuren: geschwungene Doppellinien, je Fahrer mit eigenem Rhythmus
				float spur = 0.0, seite = 0.0;
				for (int k = 0; k < 7; k++) {
					float f = float(k);
					float mitte = (f - 3.0) * 2.9 + (3.0 + mod(f * 1.7, 2.6)) * sin(p.b / (8.0 + mod(f * 3.3, 5.0)) + f * 2.1);
					float a = p.g - mitte;
					float br = 0.11 + 0.10 * abs(cos(p.b / (8.0 + mod(f * 3.3, 5.0)) + f * 2.1 + 1.57));
					float w = 1.0 - smoothstep(br * 0.6, br + max(fwidth(p.g), 0.02), abs(a));
					spur = max(spur, w * br / (br + fwidth(p.g) * 0.7));
					seite += w * sign(a);
				}
				float glatt = p.r * smoothstep(0.25, 0.7, mat.albedo_height.g * color_map.g + 0.12);
				float neigung = cos(rille * TAU) * 0.42 * scharf * (1.0 - spur * 0.85) - seite * 0.20 + kante * 0.3 * sign(fract(bahn) - 0.5);
				vec3 quer = normalize(vec3(-d.y, 0.0, d.x)); // lokal (x, z) nach Welt (-z, x)
				NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX) * quer * neigung * glatt);
				NORMAL_MAP_DEPTH *= 1.0 - 0.75 * glatt;
				vec3 weiss = vec3(0.79, 0.825, 0.875) * (0.975 + 0.05 * fract(nr * 0.5) * 2.0 * step(0.0, 1.0)) * color_map.rgb;
				weiss *= 1.0 - 0.10 * spur - 0.05 * scharf * (0.5 + 0.5 * sin(rille * TAU)) - 0.05 * kante;
				ALBEDO = mix(ALBEDO, weiss, glatt * 0.85);
				ROUGHNESS = mix(ROUGHNESS, 0.72 - 0.12 * spur, glatt);
			}
		}
	}
}
