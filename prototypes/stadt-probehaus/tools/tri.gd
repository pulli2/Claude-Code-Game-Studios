extends SceneTree
## Zählt die Dreiecke eines Orts, größte Posten zuerst: -- <main|vorort|zentrum>
func _init(): _go.call_deferred()
func _go():
	var s=(load("res://src/%s.tscn" % OS.get_cmdline_user_args()[0]) as PackedScene).instantiate()
	root.add_child(s)
	var c := {}
	var memo := {}
	for m in s.find_children("*","GeometryInstance3D",true,false):
		var me = m.mesh if m is MeshInstance3D else (m.multimesh.mesh if m is MultiMeshInstance3D else null)
		if not me is ArrayMesh or not m.is_visible_in_tree(): continue
		var t:=0
		if memo.has(me): t=memo[me]
		else:
			for i in me.get_surface_count():
				var n: int = me.surface_get_array_index_len(i)
				t+=(n if n else me.surface_get_array_len(i))/3
		memo[me]=t
		var k:=1
		if m is MultiMeshInstance3D: k=m.multimesh.instance_count
		var name: String = str(m.name).left(24)+" "+str(m.get_parent().name).left(24)+" "+me.resource_name.left(30)+" "+me.resource_path.get_file().left(30)
		if not c.has(name): c[name]=[0,0,t]
		c[name][0]+=t*k; c[name][1]+=k
	var L=c.keys(); L.sort_custom(func(a,b): return c[a][0]>c[b][0])
	for i in mini(22, L.size()): print(c[L[i]]," ",L[i])
	quit()
