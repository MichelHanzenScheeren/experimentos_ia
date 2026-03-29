import boto3
import asyncio
import time
import os
from datetime import datetime
from pydub import AudioSegment
from amazon_transcribe.client import TranscribeStreamingClient
from amazon_transcribe.handlers import TranscriptResultStreamHandler
from amazon_transcribe.model import TranscriptEvent


class MP3TranscriptHandler(TranscriptResultStreamHandler):
    def __init__(self, output_stream, arquivo_saida='transcricao.txt'):
        super().__init__(output_stream)
        self.arquivo_saida = arquivo_saida
        self.transcricao = []

    async def handle_transcript_event(self, transcript_event: TranscriptEvent):
        results = transcript_event.transcript.results
        for result in results:
            if not result.is_partial:
                for alt in result.alternatives:
                    texto = alt.transcript
                    print(f"📝 {texto}")
                    self.transcricao.append(texto)

    def salvar(self):
        texto_completo = ' '.join(self.transcricao)
        with open(self.arquivo_saida, 'w', encoding='utf-8') as f:
            f.write(texto_completo)
        print(f"\n✅ Transcrição salva em: {self.arquivo_saida}")
        return texto_completo


async def transcrever_mp3_local(arquivo_mp3, profile_name=None, arquivo_saida='transcricao.txt'):
    print(f"🎵 Carregando arquivo: {arquivo_mp3}")

    # Iniciar contagem de tempo
    tempo_inicio = time.time()

    # 1. Converter MP3 para PCM
    audio = AudioSegment.from_mp3(arquivo_mp3)

    # Obter informações do arquivo original
    tamanho_arquivo = os.path.getsize(arquivo_mp3)

    # Configurar para o formato esperado pelo Transcribe
    # 16kHz, mono, 16-bit PCM
    audio = audio.set_frame_rate(16000).set_channels(1).set_sample_width(2)

    # Converter para bytes PCM
    pcm_data = audio.raw_data
    duracao_audio = len(audio) / 1000  # em segundos

    print(f"✅ Áudio convertido: {len(pcm_data)} bytes")
    print("   Sample rate: 16000 Hz")
    print("   Canais: 1 (mono)")
    print(f"   Duração: {duracao_audio:.2f} segundos")

    # 2. Configurar cliente Transcribe
    if profile_name:
        session = boto3.Session(profile_name=profile_name)
        credentials = session.get_credentials()

        client = TranscribeStreamingClient(
            region="us-east-1",
            credential_resolver=lambda: (
                credentials.access_key,
                credentials.secret_key,
                credentials.token
            )
        )
    else:
        client = TranscribeStreamingClient(region="us-east-1")

    # 3. Iniciar stream
    print("🚀 Iniciando transcrição em tempo real...\n")

    stream = await client.start_stream_transcription(
        language_code="pt-BR",
        media_sample_rate_hz=16000,
        media_encoding="pcm",
    )

    handler = MP3TranscriptHandler(stream.output_stream, arquivo_saida)

    # 4. Enviar áudio em chunks
    async def enviar_audio():
        chunk_size = 1024 * 8  # 8KB por chunk

        for i in range(0, len(pcm_data), chunk_size):
            chunk = pcm_data[i:i + chunk_size]
            await stream.input_stream.send_audio_event(audio_chunk=chunk)

        await stream.input_stream.end_stream()
        print("\n🎬 Áudio enviado completamente")

    # 5. Processar
    await asyncio.gather(enviar_audio(), handler.handle_events())

    # 6. Salvar resultado
    texto_transcrito = handler.salvar()

    # Calcular tempo total
    tempo_total = time.time() - tempo_inicio

    # 7. Criar arquivo auxiliar com detalhes da transcrição
    arquivo_aux = arquivo_saida.replace('.txt', '_aux.txt')
    numero_palavras = len(texto_transcrito.split())
    numero_caracteres = len(texto_transcrito)

    detalhes = f"""DETALHES DA TRANSCRIÇÃO
{'='*50}

Arquivo Original: {arquivo_mp3}
Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}

INFORMAÇÕES DO ÁUDIO:
- Tamanho do arquivo: {tamanho_arquivo / 1024:.2f} KB ({tamanho_arquivo / (1024*1024):.2f} MB)
- Duração: {duracao_audio:.2f} segundos ({duracao_audio/60:.2f} minutos)
- Sample Rate: 16000 Hz
- Canais: 1 (mono)

INFORMAÇÕES DA TRANSCRIÇÃO:
- Tempo de processamento: {tempo_total:.2f} segundos
- Número de palavras: {numero_palavras}
- Número de caracteres: {numero_caracteres}
- Arquivo de saída: {arquivo_saida}

ESTATÍSTICAS:
- Velocidade de processamento: {duracao_audio/tempo_total:.2f}x tempo real
- Palavras por minuto (estimado): {(numero_palavras / duracao_audio) * 60:.1f}
"""

    with open(arquivo_aux, 'w', encoding='utf-8') as f:
        f.write(detalhes)

    print(f"📊 Detalhes salvos em: {arquivo_aux}")

    return texto_transcrito

# Exemplo de uso


async def main():
    # Sem perfil (credenciais padrão)
    await transcrever_mp3_local(
        arquivo_mp3='audio/audio.mp3',
        arquivo_saida='transcricao/transcricao.txt'
    )

# Executar
if __name__ == "__main__":
    asyncio.run(main())
