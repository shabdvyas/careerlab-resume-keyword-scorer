import re
from collections import Counter

STOP = set("the and for with you will are our this that from have has your work team years experience required skills ability strong".split())

def tokens(text):
    return [w for w in re.findall(r"[a-z][a-z+#.-]{1,}", text.lower()) if w not in STOP]

def extract_keywords(jd, top=20):
    counts = Counter(tokens(jd))
    # bigrams capture phrases like "machine learning"
    words = tokens(jd)
    bigrams = Counter(f"{a} {b}" for a, b in zip(words, words[1:]))
    ranked = counts.most_common(top)
    phrases = [(p, c) for p, c in bigrams.most_common(8) if c > 1]
    return ranked, phrases

def score_resume(resume, jd):
    ranked, phrases = extract_keywords(jd)
    resume_low = resume.lower()
    resume_counts = Counter(tokens(resume))
    total_weight = sum(c for _, c in ranked) + sum(c * 2 for _, c in phrases)
    earned, matched, missing = 0, [], []
    for word, weight in ranked:
        if resume_counts.get(word, 0):
            earned += weight * min(1.0, 0.6 + 0.2 * resume_counts[word])
            matched.append((word, resume_counts[word]))
        else:
            missing.append((word, weight))
    for phrase, weight in phrases:
        if phrase in resume_low:
            earned += weight * 2
            matched.append((phrase, resume_low.count(phrase)))
        else:
            missing.append((phrase, weight * 2))
    pct = round(100 * earned / total_weight, 1) if total_weight else 0.0
    grade = "A" if pct >= 85 else "B" if pct >= 70 else "C" if pct >= 55 else "D" if pct >= 40 else "F"
    density = round(100 * sum(c for _, c in matched) / max(1, len(tokens(resume))), 2)
    return pct, grade, matched, sorted(missing, key=lambda x: -x[1]), density

def main():
    jd = ("AI Engineer role building machine learning models in Python. "
          "Experience with machine learning, deep learning, data pipelines, "
          "Python, APIs, model deployment, cloud services and data analysis. "
          "Strong Python and machine learning skills required.")
    resume = ("AI Engineer skilled in Python, machine learning and deep learning. "
              "Built data pipelines and REST APIs, deployed models to cloud services. "
              "Data analysis with Python dashboards for stakeholders.")
    pct, grade, matched, missing, density = score_resume(resume, jd)
    print("=== Resume Keyword Scorer ===")
    print(f"Match score : {pct}%  (Grade {grade})")
    print(f"Keyword density in resume: {density}%")
    print("\nMatched keywords:")
    for word, n in matched:
        print(f"  + {word:<22} x{n}")
    print("\nMissing / weak keywords (highest impact first):")
    for word, w in missing[:8]:
        print(f"  - {word:<22} weight {w}")
    print("\nTip: add missing keywords only where you have real evidence.")

if __name__ == "__main__":
    main()
