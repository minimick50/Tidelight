extends Node
# Loads textures. A file placed in an "art" folder next to the game (same sub-folders as res://art)
# replaces the built-in one, so new artwork can be dropped in without rebuilding.

var _cache := {}
var _ext_root := ""

func _ready() -> void:
	var exe_dir := OS.get_executable_path().get_base_dir()
	if DirAccess.dir_exists_absolute(exe_dir + "/art"):
		_ext_root = exe_dir + "/art/"

func tex(path: String) -> Texture2D:
	if _cache.has(path):
		return _cache[path]
	var t: Texture2D = null
	if _ext_root != "":
		for ext in [".png", ".webp", ".jpg"]:
			var p = _ext_root + path + ext
			if FileAccess.file_exists(p):
				var img := Image.load_from_file(p)
				if img:
					if path.begins_with("sprites/"):
						img = _trim(img)
					img.generate_mipmaps()
					t = ImageTexture.create_from_image(img)
					break
	if t == null:
		for ext in [".png", ".jpg", ".webp"]:
			var rp = "res://art/" + path + ext
			if ResourceLoader.exists(rp):
				t = load(rp)
				break
	_cache[path] = t
	return t

func sprite(name: String) -> Texture2D:
	return tex("sprites/" + name)

func scene(name: String) -> Texture2D:
	return tex("scenes/" + name)

# New sprite art straight from an image generator has empty space around it: cut it to the drawing,
# so its feet sit on the ground and it is sized like the built-in art.
func _trim(img: Image) -> Image:
	if img.detect_alpha() == Image.ALPHA_NONE:
		return img
	if img.get_format() != Image.FORMAT_RGBA8:
		img.convert(Image.FORMAT_RGBA8)
	var r := img.get_used_rect()
	if r.size.x <= 0 or r.size.y <= 0 or r.size == img.get_size():
		return img
	return img.get_region(r)
