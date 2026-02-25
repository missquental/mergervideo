import streamlit as st
from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_videoclips
import tempfile
import os

def merge_audio_video(audio_path, video_path, output_path):
    """Merge audio and video files with video looping to match audio duration"""
    try:
        # Load clips
        audio_clip = AudioFileClip(audio_path)
        video_clip = VideoFileClip(video_path)
        
        # Get durations
        audio_duration = audio_clip.duration
        video_duration = video_clip.duration
        
        # Loop video if audio is longer
        if audio_duration > video_duration:
            # Calculate number of loops needed
            loops_needed = int(audio_duration / video_duration) + 1
            video_clips = [video_clip] * loops_needed
            final_video = concatenate_videoclips(video_clips)
        else:
            final_video = video_clip
        
        # Trim video to exact audio length
        final_video = final_video.subclip(0, audio_duration)
        
        # Set audio to video
        final_video = final_video.set_audio(audio_clip)
        
        # Write output
        final_video.write_videofile(
            output_path,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True
        )
        
        return True, "Berhasil digabung!"
    except Exception as e:
        return False, f"Error: {str(e)}"

# UI
st.title("🎵 Audio Video Merger")
st.markdown("Gabungkan audio dan video menjadi file MP4 dengan video loop")

# File uploaders
audio_file = st.file_uploader("Upload Audio (MP3/WAV)", type=['mp3', 'wav'])
video_file = st.file_uploader("Upload Video (MP4/AVI/MOV)", type=['mp4', 'avi', 'mov'])

if audio_file and video_file:
    # Create temporary files
    with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp_audio:
        tmp_audio.write(audio_file.getvalue())
        audio_path = tmp_audio.name
    
    with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_video:
        tmp_video.write(video_file.getvalue())
        video_path = tmp_video.name
    
    # Output file path
    output_path = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4').name
    
    # Merge button
    if st.button("Proses Gabungan"):
        with st.spinner("Memproses..."):
            success, message = merge_audio_video(audio_path, video_path, output_path)
            
            if success:
                st.success(message)
                # Download button
                with open(output_path, "rb") as file:
                    st.download_button(
                        label="Download MP4",
                        data=file,
                        file_name="hasil_gabungan.mp4",
                        mime="video/mp4"
                    )
            else:
                st.error(message)
    
    # Cleanup temporary files
    for path in [audio_path, video_path, output_path]:
        if os.path.exists(path):
            os.unlink(path)
else:
    st.info("Silakan upload kedua file audio dan video")

st.markdown("---")
st.caption("Dibuat dengan Streamlit & MoviePy")
