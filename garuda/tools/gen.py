import sys; from tts import tts
L=open('/home/user/if-olif-/garuda/script_isan.txt').read().strip().split('\n')
SE=[(0,6),(6,15),(15,23),(23,32),(32,40)]; m,v,tag=sys.argv[1:4]; k=int(sys.argv[4]); a,b=SE[k]; tts(m,v,'\n'.join(L[a:b]),f'nar/{tag}{k}.wav')
