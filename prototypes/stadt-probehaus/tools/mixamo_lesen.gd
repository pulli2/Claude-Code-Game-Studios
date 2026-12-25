extends SceneTree
## godot --headless -s tools/mixamo_lesen.gd -- <fbx-Ordner> <json-Ordner>: liest Mixamo-Aufnahmen für tools/menschen.py. Weltdrehung jedes Knochens gegen die T-Haltung und Hüftweg
func _init():
	var a := OS.get_cmdline_user_args()
	for f in DirAccess.get_files_at(a[0]):
		if not f.ends_with(".fbx"): continue
		var d := FBXDocument.new(); var s := FBXState.new()
		d.append_from_file(a[0]+"/"+f, s)
		var n := d.generate_scene(s, 30)
		var k: Skeleton3D = n.find_children("*","Skeleton3D",true,false)[0]
		var p: AnimationPlayer = n.find_children("*","AnimationPlayer",true,false)[0]
		var an := p.get_animation(p.get_animation_list()[0])
		var nk := k.get_bone_count()
		var names := []; var ruhe := []; var gr := []
		for i in nk:
			names.append(k.get_bone_name(i).trim_prefix("mixamorig").lstrip("0123456789").lstrip("_:"))
			var r := k.get_bone_global_rest(i); gr.append(r); ruhe.append([r.origin.x,r.origin.y,r.origin.z])
		var tr := {}; var tp := {}
		for t in an.get_track_count():
			var b := k.find_bone(str(an.track_get_path(t).get_subname(0)))
			if an.track_get_type(t)==Animation.TYPE_ROTATION_3D: tr[b]=t
			elif an.track_get_type(t)==Animation.TYPE_POSITION_3D: tp[b]=t
		var bilder := []
		for z in int(round(an.length*30))+1:
			var g := []; var zeile := []; var ort := []
			for i in nk:
				var r := k.get_bone_rest(i)
				var q: Quaternion = an.rotation_track_interpolate(tr[i], z/30.0) if tr.has(i) else r.basis.get_rotation_quaternion()
				var o: Vector3 = an.position_track_interpolate(tp[i], z/30.0) if tp.has(i) else r.origin
				var e := k.get_bone_parent(i)
				var t := Transform3D(Basis(q), o)
				g.append(t if e<0 else (g[e] as Transform3D)*t)
				var w: Quaternion = (g[i].basis * (gr[i] as Transform3D).basis.orthonormalized().inverse()).get_rotation_quaternion()
				zeile.append([snappedf(w.x,.00001),snappedf(w.y,.00001),snappedf(w.z,.00001),snappedf(w.w,.00001)])
				ort.append([snappedf(g[i].origin.x,.0001),snappedf(g[i].origin.y,.0001),snappedf(g[i].origin.z,.0001)])
			bilder.append([zeile,ort])
		var j := FileAccess.open(a[1]+"/"+f.get_basename()+".json", FileAccess.WRITE)
		j.store_string(JSON.stringify({"namen":names,"ruhe":ruhe,"bilder":bilder})); j.close()
		print(f, " ", bilder.size(), " Skel ", (k.transform), " Kopf ", ruhe[names.find("Head")], " LeftHand ", ruhe[names.find("LeftHand")])
	quit()
