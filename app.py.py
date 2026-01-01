from flask import Flask, request, send_file, jsonify
import yt_dlp
import os
import tempfile

app = Flask(__name__)

@app.route('/download', methods=['POST'])
def download_engine():
    # 1. Get the data sent from the Android App
    data = request.json
    url = data.get('url')
    file_format = data.get('format', 'mp4') # Default to video
    quality = data.get('quality', '720')    # Default to 720p

    # 2. Create a temporary place to store the video
    tmpdir = tempfile.gettempdir()
    
    # 3. Configure yt-dlp (The "Heavy Lifter")
    ydl_opts = {
        'outtmpl': f'{tmpdir}/%(title)s.%(ext)s',
        'noplaylist': True,
        'quiet': True,
    }

    # Set logic for Audio (MP3) or Video (MP4)
    if file_format == 'mp3':
        ydl_opts['format'] = 'bestaudio/best'
        ydl_opts['postprocessors'] = [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
        }]
    else:
        # Get best video up to chosen quality + best audio
        ydl_opts['format'] = f'bestvideo[height<={quality}]+bestaudio/best/best'

    # 4. Execute the Download
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)
            
            # If it's MP3, yt-dlp changes the extension after processing
            if file_format == 'mp3':
                file_path = file_path.rsplit('.', 1)[0] + '.mp3'
            
            # 5. Send the file to the phone and delete from server after
            return send_file(file_path, as_attachment=True)
            
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)