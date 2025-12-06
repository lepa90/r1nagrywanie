
from django.shortcuts import render, redirect
from .models import Recording
from django.core.files.storage import FileSystemStorage
import speech_recognition as sr
import os
from pydub import AudioSegment

def upload_audio(request):
	transcript = None
	error = None
	if request.method == 'POST' and request.FILES.get('audio_file'):
		audio_file = request.FILES['audio_file']
		fs = FileSystemStorage()
		filename = fs.save(audio_file.name, audio_file)
		file_path = fs.path(filename)

		# Konwersja do WAV jeśli plik nie jest WAV
		wav_path = file_path
		try:
			if not os.path.exists(file_path):
				raise FileNotFoundError(f'Plik nie istnieje: {file_path}')
			if not file_path.lower().endswith('.wav'):
				sound = AudioSegment.from_file(file_path)
				wav_path = file_path + '.wav'
				sound.export(wav_path, format='wav')
		except Exception as e:
			error = f"Błąd konwersji pliku audio: {e}"

		if not error:
			recognizer = sr.Recognizer()
			try:
				with sr.AudioFile(wav_path) as source:
					audio = recognizer.record(source)
				transcript = recognizer.recognize_google(audio, language='pl-PL')
			except Exception as e:
				error = f"Błąd rozpoznawania: {e}"

			Recording.objects.create(audio_file=filename, transcript=transcript if not error else error)
		else:
			Recording.objects.create(audio_file=filename, transcript=error)
		return redirect('recordings:audio_list')

	return render(request, 'recordings/upload_audio.html', {'transcript': transcript, 'error': error})

def audio_list(request):
	transcript = None
	error = None
	if request.method == 'POST' and request.FILES.get('audio_file'):
		audio_file = request.FILES['audio_file']
		fs = FileSystemStorage()
		filename = fs.save(audio_file.name, audio_file)
		file_path = fs.path(filename)

		# Konwersja do WAV jeśli plik nie jest WAV
		wav_path = file_path
		try:
			if not os.path.exists(file_path):
				raise FileNotFoundError(f'Plik nie istnieje: {file_path}')
			if not file_path.lower().endswith('.wav'):
				sound = AudioSegment.from_file(file_path)
				wav_path = file_path + '.wav'
				sound.export(wav_path, format='wav')
		except Exception as e:
			error = f"Błąd konwersji pliku audio: {e}"

		if not error:
			recognizer = sr.Recognizer()
			try:
				with sr.AudioFile(wav_path) as source:
					audio = recognizer.record(source)
				transcript = recognizer.recognize_google(audio, language='pl-PL')
			except Exception as e:
				error = f"Błąd rozpoznawania: {e}"

			Recording.objects.create(audio_file=filename, transcript=transcript if not error else error)

	recordings = Recording.objects.all().order_by('-created_at')
	return render(request, 'recordings/audio_list.html', {'recordings': recordings, 'transcript': transcript, 'error': error})


def delete_recording(request, pk):
	recording = Recording.objects.filter(pk=pk).first()
	if recording:
		# usuń plik z dysku
		if recording.audio_file and os.path.exists(recording.audio_file.path):
			os.remove(recording.audio_file.path)
		# usuń wpis z bazy
		recording.delete()
	return redirect('recordings:audio_list')
