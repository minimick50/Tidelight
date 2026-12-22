extends SceneTree
# Puts new pictures into the form the game keeps them in. Run it after adding or changing one:
#   godot --headless --path . -s res://tools/art.gd
# A PNG dropped anywhere in art/ becomes a WebP with exactly the same pixels. The painted surfaces (design/tex/l_*.png, made by
# blender/paint_tex.py) become art/tex/*.res, squeezed the way graphics cards read them. JPG paintings stay as they are.
# Afterwards tools/squeeze.py packs the .res files tighter (tools/mk.sh and release.sh do that).

const LOOSE := ["l_water", "l_fleck"]            # these two are read as data by the shaders, so they are never squeezed
const MARK := '[remap]\n\nimporter="keep"\n'

func _init() -> void:
	for dir in ["art/sprites", "art/ui", "art/stage", "art/scenes", "art/tex"]:
		for f in DirAccess.get_files_at("res://" + dir):
			if f.ends_with(".png") and f != "icon.png":
				_webp("res://%s/%s" % [dir, f], "res://%s/%s.webp" % [dir, f.get_basename()])
				DirAccess.remove_absolute("res://%s/%s" % [dir, f])
				DirAccess.remove_absolute("res://%s/%s.import" % [dir, f])
			elif f.get_extension() in ["jpg", "webp"]:
				_keep("res://%s/%s" % [dir, f])
	for f in DirAccess.get_files_at("res://design/tex"):
		if not f.ends_with(".png"):
			continue
		var n := f.get_basename()
		if n in LOOSE:
			_webp("res://design/tex/" + f, "res://art/tex/%s.webp" % n)
			continue
		var img := Image.load_from_file("res://design/tex/" + f)
		var flat := img.detect_alpha() == Image.ALPHA_NONE
		img.convert(Image.FORMAT_RGB8 if flat else Image.FORMAT_RGBA8)
		if not flat:
			img.fix_alpha_edges()
		img.generate_mipmaps()
		img.compress(Image.COMPRESS_S3TC, Image.COMPRESS_SOURCE_GENERIC)
		ResourceSaver.save(img, "res://art/tex/%s.res" % n, ResourceSaver.FLAG_COMPRESS)
		print("%s.res %s" % [n, img.get_format()])
	quit()

func _webp(from: String, to: String) -> void:
	var img := Image.load_from_file(from)
	img.convert(Image.FORMAT_RGB8 if img.detect_alpha() == Image.ALPHA_NONE else Image.FORMAT_RGBA8)
	img.fix_alpha_edges()
	img.save_webp(to, false)
	_keep(to)

func _keep(f: String) -> void:
	var o := FileAccess.open(f + ".import", FileAccess.WRITE)
	o.store_string(MARK)
