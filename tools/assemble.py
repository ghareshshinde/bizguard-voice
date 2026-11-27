"""Joins the animated scenes and the recorded demo core into the silent demo video using xfade transitions."""
import glob, os, subprocess
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'submission')
os.chdir(root)
core_src = glob.glob('/tmp/vid/*.webm')[0]
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', core_src, '-r', '25', '-vf', 'scale=1280:720,format=yuv420p',
                '-c:v', 'libx264', '-crf', '18', '-an', 'scenes/core.mp4'], check=True)
def dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).decode())
# (file, transition into it)
seq = [('s1', None), ('s2', 'fadeblack'), ('s3', 'slideleft'), ('s4', 'wipeleft'), ('core', 'fade'),
       ('s6', 'fade'), ('s7', 'slideleft'), ('s8', 'wipeleft'), ('s5', 'fadeblack')]
D = 0.5
inputs, chains, total = [], [], 0.0
prev = '[0]'
for i, (name, tr) in enumerate(seq):
    f = 'scenes/%s.mp4' % name
    inputs += ['-i', f]
    d = dur(f)
    if i == 0:
        total = d
        continue
    off = total - D
    out = '[x%d]' % i
    chains.append('%s[%d]xfade=transition=%s:duration=%s:offset=%.2f%s' % (prev, i, tr, D, off, out))
    prev = out
    total = total + d - D
chains.append('%sfade=t=out:st=%.2f:d=0.5[v]' % (prev, total - 0.5))
out = 'BizGuard-Voice-demo-silent-v9.mp4'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + inputs + ['-filter_complex', ';'.join(chains), '-map', '[v]',
                '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-an', '-movflags', '+faststart', out], check=True)
print(out, round(dur(out), 2), 'expected', round(total, 2))
