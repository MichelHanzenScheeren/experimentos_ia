# experimentos_ia

Repositório com experimentos envolvendo o Amazon Bedrock e outros serviços de IA, focados em transcrição de áudio e integração com modelos de linguagem.

---

## Estrutura

```
experimentos_ia/
├── ask_claude.py              # Invoca o Claude via AWS Bedrock
├── aws_transcribe.py          # Transcrição de áudio com AWS Transcribe (streaming)
├── whisper.py                 # Transcrição em lote com OpenAI Whisper (local)
├── list_foundation_models.py  # Lista modelos disponíveis no AWS Bedrock
└── commands_whisper.txt       # Comandos de instalação e uso do Whisper
```

---

## Experimentos

### 1. `ask_claude.py` — Claude via AWS Bedrock
Demonstração de chamada ao modelo `claude-v2.1` usando o `boto3`. O exemplo envia um prompt de recomendação de produto e imprime a resposta JSON.

### 2. `aws_transcribe.py` — AWS Transcribe Streaming
Transcreve arquivos MP3 usando a API de streaming do AWS Transcribe. Converte o áudio para PCM (16kHz, mono, 16-bit) com `pydub` e processa de forma assíncrona. Gera um arquivo `.txt` com a transcrição e um auxiliar com métricas (palavras, caracteres, tempo de processamento).

### 3. `whisper.py` — Whisper Local (em lote)
Transcreve arquivos de áudio de uma pasta inteira usando o Whisper da OpenAI, executado localmente. Suporta múltiplos formatos (MP3, MP4, WAV, M4A, OGG, FLAC, WebM, MKV) e diferentes tamanhos de modelo.

### 4. `list_foundation_models.py` — Listagem de Modelos Bedrock
Lista os modelos de fundação disponíveis na sua conta AWS via `boto3`.

---

## Pré-requisitos

- Python 3.10+
- Credenciais AWS configuradas (perfil `miguelito` ou ajuste o parâmetro `profile_name` nos scripts)
- GPU com CUDA 12.1+ (opcional, para o Whisper em modo acelerado)

---

## Instalação

### Dependências AWS (Bedrock e Transcribe)
```bash
pip install boto3 amazon-transcribe pydub
```

### Dependências Whisper (GPU com CUDA 12.1)
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
pip install -U openai-whisper
```

> Para CPU apenas, omita o `--index-url` e o PyTorch será instalado sem suporte a CUDA.

---

## Execução

### Claude via Bedrock
```bash
python ask_claude.py
```

### Listar modelos disponíveis no Bedrock
```bash
python list_foundation_models.py
```

### Transcrição com AWS Transcribe
```bash
python aws_transcribe.py
```
> Ajuste o caminho do arquivo de entrada dentro do script antes de rodar.

### Transcrição em lote com Whisper
```bash
python whisper.py \
  --model medium \
  --language pt \
  --input_dir ./audios \
  --output_dir ./transcricoes
```

**Opções disponíveis:**

| Parâmetro | Descrição | Padrão |
|---|---|---|
| `--model` | Tamanho do modelo: `tiny`, `base`, `small`, `medium`, `large`, `large-v2`, `large-v3` | `medium` |
| `--language` | Código do idioma (ex: `pt`, `en`). Se omitido, detecta automaticamente | auto-detect |
| `--input_dir` | Pasta com os arquivos de áudio | obrigatório |
| `--output_dir` | Pasta onde as transcrições `.txt` serão salvas | obrigatório |
