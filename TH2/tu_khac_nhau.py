import sys

lines = sys.stdin.read().splitlines()

if lines:
    n = int(lines[0].strip())
    punctuation = set(",.?!:;()-/")
    freq = {}

    for line in lines[1:n + 1]:
        cleaned_chars = []
        for ch in line:
            if ch in punctuation:
                cleaned_chars.append(' ')
            else:
                cleaned_chars.append(ch.lower())
        
        cleaned_line = "".join(cleaned_chars)
        words = cleaned_line.split()

        for w in words:
            word = "".join(c for c in w if not c.isdigit())
            if word:
                freq[word] = freq.get(word, 0) + 1

    sorted_words = sorted(freq.items(), key=lambda x: (-x[1], x[0]))

    for word, count in sorted_words:
        print(f"{word} {count}")