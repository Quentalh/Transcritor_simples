import torch
import whisper
import speech_recognition as sr
import tempfile
import os
import subprocess


# Função para mudar o microfone padrão para o monitor do linux.
#fazendo com que o audio gravado seja apenas aquele produzido pelo sitema,
#sem interferencia externa.
def ativar_monitor_linux():
    print("Configurando roteamento automático de áudio no Linux Mint...")
    try:
        # 1. Salva o microfone original para podermos devolver depois
        mic_original = subprocess.check_output("pactl get-default-source", shell=True).decode().strip()
        
        # 2. Descobre qual é a saída de som atual (seu fone de ouvido ou alto-falante)
        saida_atual = subprocess.check_output("pactl get-default-sink", shell=True).decode().strip()
        
        # O nome do Monitor no Linux é sempre o nome da saída + ".monitor"
        monitor = f"{saida_atual}.monitor"
        
        # 3. Força o sistema a usar o Monitor como entrada padrão
        subprocess.run(f"pactl set-default-source {monitor}", shell=True, check=True)
        print("🔊 Áudio interno isolado e ativado com sucesso!")
        
        return mic_original
    #Caso a função falhe em mudar o 'microfone' o microfone original default é usado.
    except Exception as e:
        print(f"Não foi possível automatizar o áudio. Erro: {e}")
        return None

#Retorna o microfone default do sistema para o microfone físico padrão que
#estava sendo usado originalmente.
def restaurar_microfone_linux(mic_original):
    if mic_original:
        try:
            # Devolve o sistema para o microfone físico original
            subprocess.run(f"pactl set-default-source {mic_original}", shell=True, check=True)
            print("🎤 Microfone físico restaurado com sucesso.")
        except:
            pass

#Verifica se o CUDA(GPU) está disponivel
#Caso não o script e o modelo vão rodar na CPU normalmente.

if torch.cuda.is_available():
    computing = 'cuda' 
else:
    computing = 'cpu'

#Carrega o modelo whisper-small para ser acessado através da variavel model 
# e rodar através do dispositivo estabelecido antes.
model = whisper.load_model('small').to( computing)

#Cria um objeto da classe speech recognizer
x = sr.Recognizer()

#Desativa o mecanismo dinamico de anti-ruido já que videos geralmente não tem ruidos e interrupções,
#além de assegurar que o audio não está sendo cortado de nenhuma forma.
x.dynamic_energy_threshold = False

#Coloca o nivel minimo de volume para que o audio seja processado
x.energy_threshold = 400


#Loop de funcionamento principal do script
while True:
    pergunta = input('Do you want to perform a transcription? (y/n): ')
    if pergunta.lower() == 'y':
        duracao = int(input('Enter the duration of the audio clip to be recorded in seconds (type 0 or lower for indefinite recording): '))
        if duracao <= 0:
            duracao = False
        track = b""
        contador = 0
        mic_original = ativar_monitor_linux()

        #Define o microphone default do dispositivo como fonte de audio
        with sr.Microphone(sample_rate=16000) as source:
            if duracao:
                print(f'Listening for {duracao} seconds...')
            else:
                print('Listening indefinitely, press Ctrl+C to stop')

            try:
                while True:

                    #Captura do trecho de cada segundo de som que é concatenado na variavel track.
                    sound = x.record(source, duration=1)
                    track += sound.get_raw_data()
                    contador += 1
                    if duracao and contador >= duracao:
                        print('Duration limit reached.')
                        break
            #Captura de comando para encerrar o script, em caso de limite de gravação indefinido
            except KeyboardInterrupt:
                    print('Stopping recording')
        #inicio do processo de transcrição da junção do audio capturado.
        if len(track) > 0:
                print('Starting transcription')

                track_fv = sr.AudioData(track,16000,sample_width=2)

                #Criação de um arquivo .wav temporario que é aceito para analiso no modelo whisper.
                with tempfile.NamedTemporaryFile(suffix='.wav',delete=False) as temp_file:
                    temp_file.write(track_fv.get_wav_data())
                    temp_path = temp_file.name
                try:
                    #Envio do arquivo para o modelo, e retorno da transcrição do audio no terminal.
                    transcricao = model.transcribe(temp_path,fp16=True)
                    print('Transcription completed, transcribed text: ')
                    print(transcricao['text'])
                #Bloco para detecção de erros.
                except Exception as e:
                    print('Error in transcription')
                    print(f'Cause: {repr(e)}')
                    #finally usado para assegurar a deleção dos arquivos temporarios, e restaurar o microfone padrão original do sistema.
                finally:
                    if 'temp_path' in locals() and os.path.exists(temp_path):
                        os.remove(temp_path)
                    restaurar_microfone_linux(mic_original)
    elif pergunta.lower() == 'n':
        print('Closing script')
        break
    else:
        print('Invalid response, please type "y" for yes or "n" for no.')


        

            
        



        


    




