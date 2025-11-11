from PIL import Image

# Criar uma imagem preta de 1280x720
img = Image.new('RGB', (1280, 720), color = 'black')
img.save('thumbnail_creator/app/static/images/default_background.png')
