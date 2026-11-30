import math, random
def detect(samples, rate, frequencies):
    return max(frequencies, key=lambda f: abs(sum(x*complex(math.cos(2*math.pi*f*i/rate), -math.sin(2*math.pi*f*i/rate)) for i,x in enumerate(samples))))
def demo():
    rng=random.Random(42); rate=1000
    signal=[math.sin(2*math.pi*120*i/rate)+rng.gauss(0,.4) for i in range(rate)]
    result=detect(signal,rate,range(80,161)); assert result==120; print('Detected Hz:',result)

if __name__ == "__main__":
    demo()
