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
            remove_temp=True,
            logger=None  # Disable progress bar to avoid conflicts
        )
        
        # Close clips to free memory
        audio_clip.close()
        video_clip.close()
        if 'final_video' in locals():
            final_video.close()
        
        return True, "Berhasil digabung!"
    except Exception as e:
        return False, f"Error: {str(e)}"

# UI
st.title("🎵 Audio Video Merger")
st.markdown("Gabungkan audio dan video menjadi file MP4 dengan video loop")

# File uploaders
audio_file = st.file_uploader("Upload Audio (MP3/WAV)", type=['mp3', 'wav'])
video_file = st.file_uploader("Upload Video (MP4/AVI/MOV)", type=['mp4', 'avi', 'mov'])

# Session state untuk menyimpan path file
if 'output_path' not in st.session_state:
    st.session_state.output_path = None
if 'processing_complete' not in st.session_state:
    st.session_state.processing_complete = False

if audio_file and video_file:
    # Auto process when both files are uploaded
    if st.button("Mulai Proses Gabungan"):
        with st.spinner("Memproses file... Mohon tunggu beberapa saat"):
            # Create temporary files
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp_audio:
                tmp_audio.write(audio_file.getvalue())
                audio_path = tmp_audio.name
            
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tmp_video:
                tmp_video.write(video_file.getvalue())
                video_path = tmp_video.name
            
            # Output file path
            output_path = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4').name
            
            # Store paths in session state for cleanup
            st.session_state.audio_path = audio_path
            st.session_state.video_path = video_path
            st.session_state.output_path = output_path
            
            # Process merger
            success, message = merge_audio_video(audio_path, video_path, output_path)
            
            if success:
                st.session_state.processing_complete = True
                st.success("✅ " + message)
                
                # Auto download
                with open(output_path, "rb") as file:
                    st.download_button(
                        label="📥 Download Hasil (MP4)",
                        data=file,
                        file_name="hasil_gabungan.mp4",
                        mime="video/mp4",
                        key="download_button"
                    )
                    
                st.info("📁 File akan otomatis terdownload. Jika tidak, klik tombol download di atas.")
            else:
                st.error("❌ " + message)
                
    # Show download button if processing was completed
    elif st.session_state.processing_complete and st.session_state.output_path:
        with open(st.session_state.output_path, "rb") as file:
            st.download_button(
                label="📥 Download Ulang Hasil (MP4)",
                data=file,
                file_name="hasil_gabungan.mp4",
                mime="video/mp4",
                key="re_download_button"
            )
else:
    st.info("📤 Silakan upload file audio dan video untuk memulai proses")

# Cleanup temporary files when app reloads or closes
def cleanup_temp_files():
    temp_paths = [
        st.session_state.get('audio_path'),
        st.session_state.get('video_path'),
        st.session_state.get('output_path')
    ]
    
    for path in temp_paths:
        if path and os.path.exists(path):
            try:
                os.unlink(path)
            except:
                pass

# Add some styling
st.markdown("---")
st.caption("💡 Tips: Format yang didukung - Audio: MP3/WAV | Video: MP4/AVI/MOV")
st.caption("⚡ Dibuat dengan Streamlit & MoviePy")

# Auto cleanup on refresh/close
cleanup_temp_files()
