import argparse
import whisper
from pathlib import Path

AUDIO_EXTENSIONS = {
    ".mp3", ".mp4", ".wav", ".m4a", ".ogg", ".flac", ".webm", ".mkv"
}


def transcribe_folder(input_dir: str, output_dir: str, model_name: str, language: str | None):
    model = whisper.load_model(model_name)
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    audio_files = [f for f in input_path.iterdir(
    ) if f.suffix.lower() in AUDIO_EXTENSIONS]

    if not audio_files:
        print(f"Nenhum arquivo de áudio encontrado em: {input_path}")
        return

    print(f"Modelo: {model_name} | Idioma: {language or 'auto-detectar'}")
    print(f"Arquivos encontrados: {len(audio_files)}\n")

    for audio_file in sorted(audio_files):
        output_file = output_path / audio_file.with_suffix(".txt").name
        print(f"Transcrevendo: {audio_file.name} ...")

        result = model.transcribe(str(audio_file), language=language)

        output_file.write_text(result["text"].strip(), encoding="utf-8")
        print(f"  Salvo em: {output_file.name}\n")

    print("Concluído.")


def main():
    parser = argparse.ArgumentParser(
        description="Transcreve arquivos de áudio para .txt usando Whisper"
    )
    parser.add_argument(
        "--input_dir", help="Pasta com os arquivos de áudio"
    )
    parser.add_argument(
        "--output_dir", help="Pasta onde as transcrições serão salvas")
    parser.add_argument(
        "--model",
        default="base",
        choices=[
            "tiny", "base", "small", "medium",
            "large", "large-v2", "large-v3"
        ],
        help="Versão do modelo Whisper (padrão: base)",
    )
    parser.add_argument(
        "--language",
        default=None,
        help="Idioma do áudio, ex: pt, en, es (padrão: auto-detectar)",
    )
    args = parser.parse_args()

    transcribe_folder(
        args.input_dir, args.output_dir,
        args.model, args.language
    )


if __name__ == "__main__":
    main()
