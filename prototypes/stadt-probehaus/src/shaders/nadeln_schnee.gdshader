shader_type spatial;
render_mode cull_disabled, diffuse_burley, alpha_to_coverage;
// Nadelbäume im Schneegebiet: wie nadeln.gdshader, dazu Schnee auf den Trieben je nach Höhe des Baums.
#define NADELN
#define SCHNEE
#include "laub.gdshaderinc"
