"""Pure image composition for the visual novel stage."""
from PIL import Image, ImageOps
from ui.presentation import ROOT, portrait_path

def render_stage(location, character=None, emotion='neutral'):
    if not location.isidentifier():
        return None
    path=ROOT/'assets'/'backgrounds'/(location+'.jpg')
    if not path.is_file():
        return None
    with Image.open(path) as source:
        stage=ImageOps.fit(source.convert('RGBA'),(1280,720))
    portrait=portrait_path(character,emotion) if character else None
    if portrait:
        with Image.open(portrait) as source:
            sprite=source.convert('RGBA')
        sprite=sprite.crop(sprite.getbbox() or (0,0,*sprite.size))
        sprite.thumbnail((450,620),Image.Resampling.LANCZOS)
        stage.alpha_composite(sprite,(170-sprite.width//4,700-sprite.height))
    return stage.convert('RGB')
