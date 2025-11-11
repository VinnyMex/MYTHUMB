from PIL import Image, ImageDraw, ImageFont
import os
import io
import requests
import base64
from flask import current_app
from stability_sdk import client
import stability_sdk.interfaces.gooseai.generation.generation_pb2 as generation
from thumbnail_creator.app.utils import load_config

def generate_thumbnail(title, background_image_path, font_name='Roboto-Bold.ttf', font_size=50, output_path='thumbnail.png'):
    """
    Gera uma thumbnail com o texto fornecido sobre uma imagem de fundo.
    """
    try:
        img = Image.open(background_image_path)
        draw = ImageDraw.Draw(img)

        font_path = os.path.join(current_app.root_path, 'static/fonts', font_name)
        try:
            font = ImageFont.truetype(font_path, font_size)
        except IOError:
            font = ImageFont.load_default()

        bbox = draw.textbbox((0, 0), title, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        width, height = img.size
        x = (width - text_width) / 2
        y = (height - text_height) / 2
        draw.text((x, y), title, font=font, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))

        img.save(output_path)
        return output_path
    except Exception as e:
        print(f"Erro ao gerar a thumbnail: {e}")
        return None

def generate_stability_image(prompt):
    """
    Gera uma imagem usando a API da Stability AI.
    """
    try:
        config = load_config()
        api_key = config.get('STABILITY_API_KEY')
        if not api_key:
            raise ValueError("A chave da API da Stability AI não foi configurada.")

        stability_api = client.StabilityInference(
            key=api_key,
            verbose=True,
            engine="stable-diffusion-xl-1024-v1-0",
        )

        answers = stability_api.generate(
            prompt=prompt,
            seed=42,
            steps=30,
            cfg_scale=8.0,
            width=1280,
            height=720,
            samples=1,
            sampler=generation.SAMPLER_K_DPMPP_2M
        )

        for resp in answers:
            for artifact in resp.artifacts:
                if artifact.type == generation.ARTIFACT_IMAGE:
                    img = Image.open(io.BytesIO(artifact.binary))
                    output_path = os.path.join(current_app.root_path, '../uploads', 'stability_image.png')
                    img.save(output_path)
                    return output_path
    except Exception as e:
        print(f"Erro ao gerar a imagem da Stability AI: {e}")
        return None

def send_to_n8n_webhook(data):
    """
    Envia os dados para o webhook do n8n.
    """
    try:
        config = load_config()
        webhook_url = config.get('N8N_WEBHOOK_URL')
        if not webhook_url:
            raise ValueError("A URL do webhook do n8n não foi configurada.")

        response = requests.post(webhook_url, json=data)
        response.raise_for_status()
        return True
    except requests.exceptions.RequestException as e:
        print(f"Erro ao enviar para o webhook do n8n: {e}")
        return False
    except ValueError as e:
        print(e)
        return False
