import json
import boto3
import urllib.parse
import os
from xml.sax.saxutils import escape

# Inicializamos los clientes de AWS
s3 = boto3.client('s3')

# Usamos us-east-1 para Polly y Comprehend por disponibilidad de servicios
polly = boto3.client('polly', region_name='us-east-1')
comprehend = boto3.client('comprehend', region_name='us-east-1')

# MEJORA SENIOR: Obtenemos el bucket de destino desde las Variables de Entorno
DESTINATION_BUCKET = os.environ.get('DESTINATION_BUCKET')

def lambda_handler(event, context):
    # Validación de seguridad para evitar fallos si la variable no está configurada
    if not DESTINATION_BUCKET:
        raise ValueError("Error de Configuración: La variable de entorno DESTINATION_BUCKET no está definida.")

    try:
        # Extraemos información del evento disparado por EventBridge
        source_bucket = event['detail']['bucket']['name']
        file_key = urllib.parse.unquote_plus(event['detail']['object']['key'])

        print(f"Iniciando procesamiento del archivo: {file_key} proveniente del bucket: {source_bucket}")

        # 1. Leer el archivo de texto (.txt) desde S3
        response = s3.get_object(Bucket=source_bucket, Key=file_key)
        text_content = response['Body'].read().decode('utf-8')

        # 2. Detectar el idioma con Amazon Comprehend (Optimizando costos leyendo solo los primeros 500 caracteres)
        text_to_detect = text_content[:500] if len(text_content) > 500 else text_content
        lang_response = comprehend.detect_dominant_language(Text=text_to_detect)
        
        lang_code = lang_response['Languages'][0]['LanguageCode']
        print(f"Idioma dominante detectado: {lang_code}")

        # 3. Seleccionar la voz neural según el idioma
        if lang_code.startswith('es'):
            voice_id = 'Mia'   # Voz Neural en Español (México)
        else:
            voice_id = 'Ruth'  # Voz Neural en Inglés (Estados Unidos)

        # 4. Sanitizar texto y envolver en etiquetas SSML para ajustar la velocidad de lectura al 85%
        escaped_text = escape(text_content)
        ssml_text = f'<speak><prosody rate="85%">{escaped_text}</prosody></speak>'

        # 5. Invocar a Amazon Polly con formato SSML
        polly_response = polly.synthesize_speech(
            Text=ssml_text,
            TextType='ssml',
            OutputFormat='mp3',
            VoiceId=voice_id,
            Engine='neural'
        )

        # 6. Guardar el flujo de audio generado en el bucket de destino
        if "AudioStream" in polly_response:
            audio_key = file_key.replace('.txt', '.mp3')

            s3.put_object(
                Bucket=DESTINATION_BUCKET,
                Key=audio_key,
                Body=polly_response['AudioStream'].read(),
                ContentType='audio/mpeg'
            )

            print(f"Audio procesado y guardado exitosamente en: s3://{DESTINATION_BUCKET}/{audio_key}")

            return {
                'statusCode': 200,
                'body': json.dumps(f'Conversión exitosa. Idioma: {lang_code}, Voz asignada: {voice_id}')
            }
        else:
            raise Exception("La API de Amazon Polly no devolvió un flujo de audio válido.")

    except Exception as e:
        print(f"Error crítico procesando el archivo {file_key}: {str(e)}")
        raise e