"""Pieces of the user's own clip used in the film: name -> (start s, length s). Extracted to WORK/name/%04d.jpg"""
V=dict(drone=(85.6,5.5),signv=(7.6,9.4),field=(53.6,3.4),pond=(27.4,2.6),trees=(108.3,1.7),fish=(180.6,2),drone2=(94.5,5.2),veg=(103.2,2.2),lime=(18.6,3),hens=(36.6,4),eggplant=(185.2,2.4),banana=(168.6,5.4),smile=(135.6,2.4),mango=(120.6,5.4),end=(216.6,4.6),visit=(205.0,2))
if __name__=='__main__':
    import sys,os
    for n,(a,d) in V.items(): os.makedirs(f'{sys.argv[1]}/{n}',exist_ok=True); print(f"ffmpeg -v error -y -ss {a} -t {d} -i clip/src.mp4 -r 30 -q:v 2 {sys.argv[1]}/{n}/%04d.jpg")
