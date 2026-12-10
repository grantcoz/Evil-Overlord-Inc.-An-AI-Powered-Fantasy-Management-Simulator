"""Pure image composition for the visual novel stage."""
from PIL import Image, ImageOps
from io import BytesIO
from base64 import b64encode
from html import escape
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
        sprite.thumbnail((410,570),Image.Resampling.LANCZOS)
        stage.alpha_composite(sprite,(100,720-sprite.height))
    return stage.convert('RGB')

def show_dialogue_stage(stage, speaker, line):
    """Render a responsive stage with escaped dialogue, never executable model HTML."""
    import streamlit as st
    buffer=BytesIO()
    stage.save(buffer,format='JPEG',quality=90)
    encoded=b64encode(buffer.getvalue()).decode('ascii')
    st.markdown(
        '<div style="position:relative;max-width:860px;margin:auto;border-radius:10px;overflow:hidden;border:1px solid #80613f">'
        f'<img alt="Fantasy location scene" src="data:image/jpeg;base64,{encoded}" style="width:100%;display:block">'
        '<div style="position:absolute;bottom:2%;left:2%;right:2%;padding:12px 16px;background:rgba(20,15,27,.94);border:1px solid #b39360;border-radius:8px;max-height:45%;overflow:auto">'
        f'<strong style="color:#e8c58a">{escape(speaker)}</strong>'
        f'<div style="color:#f5eee4;white-space:pre-wrap">{escape(line)}</div></div></div>',
        unsafe_allow_html=True)
