import torch
import whisper
import speech_recognition as sr
import tempfile
import os
from itertools import count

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

#Define contador para conta do numero de trechos de som que foram gravados apenas nessa análise.
c = count() 

#Define o microphone default do dispositivo como fonte de audio
with sr.Microphone(sample_rate=16000) as source:
    #Loop de funcionamento principal do script
    while True:
        try:
            #Captura do trecho de alguns segundos de audio dentro do speech_recognizer
            sound = x.listen(source, phrase_time_limit=7)
            #Criação de um arquivo de audio .wav temporario para extração de palavras e transcrição do trecho.
            with tempfile.NamedTemporaryFile(prefix=f'trecho{c.__next__()}',suffix='.wav',delete=False) as track:
                track.write(sound.get_wav_data())
                track_path = track.name
            #Trancrição do arquivo temporario através do modelo
            transcription = model.transcribe(track_path,fp16=True)
            print(transcription['text'].strip())
            #Deleção do arquivo temporario para não acumular na memória.
            os.remove(track_path)
            #Captura de comando para encerrar o script
        except KeyboardInterrupt:
            print('stoping transcritption script')
            if 'track_path' in locals() and os.path.exists(track_path):
                os.remove(track_path)
            break
            #Captura de "Erros" que podem ocorrer em casos normais de funcionamento do script
            #que não justificam a pausa do funcionamento do mesmo
        except (RuntimeError, sr.WaitTimeoutError, sr.UnknownValueError) as e:
            #print(f'Cause: {str(e)}')
            pass
            #finally usado para assegurar a deleção dos arquivos temporarios
        finally:
            if 'track_path' in locals() and os.path.exists(track_path):
                os.remove(track_path)
            

        

            
        



        


    




