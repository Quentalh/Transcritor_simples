# 🎙️ Transcritor de Áudio Interno com Whisper

Um script em Python desenvolvido para capturar e transcrever o áudio interno do sistema (vídeos, jogos, reuniões) de forma totalmente isolada, utilizando o modelo de inteligência artificial **Whisper** da OpenAI.

Este projeto foi otimizado para ambientes **Linux (PulseAudio)**. Ele manipula automaticamente as rotas de áudio do sistema para garantir que apenas o som do computador seja transcrito, ignorando completamente ruídos externos captados pelo microfone físico (latidos, conversas, etc.).

## ✨ Funcionalidades

- **Transcrição Offline de Alta Qualidade:** Utiliza o modelo Whisper (`small`) rodando localmente.
- **Aceleração via GPU:** Suporte automático para CUDA (NVIDIA) para transcrições rápidas.
- **Isolamento de Áudio Automático:** Usa comandos nativos do Linux (`pactl`) para criar um loopback do áudio da placa-mãe.
- **Duração Flexível:** Permite definir um tempo exato de gravação (ex: tamanho de um vídeo) ou gravar indefinidamente até ser parado pelo usuário.
- **Prevenção de Perda de Dados:** Salva o áudio com segurança na memória e transcreve tudo de uma vez, mesmo se a gravação for interrompida com `Ctrl+C`.
- **Limpeza Automática:** Gerencia e deleta arquivos de áudio temporários (`.wav`) para não lotar o armazenamento do computador.

## 🛠️ Pré-requisitos

Para rodar este projeto atualmente, você precisa de um ambiente Linux (testado no Linux Mint/Ubuntu) e as seguintes dependências de sistema instaladas:
```bash
sudo apt update
sudo apt install ffmpeg portaudio19-dev python3-venv
