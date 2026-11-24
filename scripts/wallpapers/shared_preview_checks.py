"""Small deterministic checks for the native shared PREVIEW exporter."""
from PIL import Image, ImageChops, ImageStat


def repeatability(meta):
    """Only explicit boolean declarations grant tileability; prose never does."""
    if not isinstance(meta, dict):
        raise ValueError("Shared metadata must be an object")
    claims = {}
    for key in ("tileable", "repeatable", "tiles", "tiling"):
        if type(meta.get(key)) is bool:
            claims[key] = meta[key]
    for section in ("compositing", "composition", "tiling", "tiles"):
        value = meta.get(section)
        if isinstance(value, dict):
            for key in ("tileable", "repeatable", "seamless"):
                if type(value.get(key)) is bool:
                    claims[f"{section}.{key}"] = value[key]
    if len(set(claims.values())) > 1:
        raise ValueError(f"Conflicting repeatability declarations: {claims}")
    return next(iter(claims.values()), None), claims


def hard_repeat(sprite, background=(49, 64, 76, 255)):
    """Exact adjacent copies at the actual sprite size: no gap, crop or guide line."""
    sprite = sprite.convert("RGBA")
    w, h = sprite.size
    result = Image.new("RGBA", (2*w, 2*h), background)
    for y in (0, h):
        for x in (0, w):
            result.alpha_composite(sprite, (x, y))
    return result


def native_edge_metrics(sprite):
    """Measure actual source edge differences, not resized preview edges."""
    sprite = sprite.convert("RGBA")
    w, h = sprite.size
    def differences(pic):
        lr = ImageChops.difference(pic.crop((0, 0, 1, h)), pic.crop((w-1, 0, w, h)))
        tb = ImageChops.difference(pic.crop((0, 0, w, 1)), pic.crop((0, h-1, w, h)))
        return {"left_right_mean": ImageStat.Stat(lr).mean,
                "top_bottom_mean": ImageStat.Stat(tb).mean}
    result = {"size": [w, h], "alpha": differences(sprite.getchannel("A"))}
    for name, color in (("dark", (24,35,50,255)), ("light", (227,230,234,255))):
        bg = Image.new("RGBA", sprite.size, color)
        bg.alpha_composite(sprite)
        result[name+"_composited_rgb"] = differences(bg.convert("RGB"))
    return result
