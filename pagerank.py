import os
import random
import re
import sys

DAMPING = 0.85
SAMPLES = 10000


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python pagerank.py corpus")
    corpus = crawl(sys.argv[1])
    ranks = sample_pagerank(corpus, DAMPING, SAMPLES)
    print(f"PageRank Results from Sampling (n = {SAMPLES})")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")
    ranks = iterate_pagerank(corpus, DAMPING)
    print(f"PageRank Results from Iteration")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")


def crawl(directory):
    """
    Parse a directory of HTML pages and check for links to other pages.
    Return a dictionary where each key is a page, and values are
    a list of all other pages in the corpus that are linked to by the page.
    """
    pages = dict()

    # Extract all links from HTML files
    for filename in os.listdir(directory):
        if not filename.endswith(".html"):
            continue
        with open(os.path.join(directory, filename)) as f:
            contents = f.read()
            links = re.findall(r"<a\s+(?:[^>]*?)href=\"([^\"]*)\"", contents)
            pages[filename] = set(links) - {filename}

    # Only include links to other pages in the corpus
    for filename in pages:
        pages[filename] = set(
            link for link in pages[filename]
            if link in pages
        )

    return pages


def transition_model(corpus, page, damping_factor):
    """
    Return a probability distribution over which page to visit next,
    given a current page.
    """
    N = len(corpus)
    proba = {}
    for p in corpus:
        proba[p] = (1 - damping_factor) / N
    links = corpus[page]
    if len(links) == 0:
        for p in corpus:
            proba[p] = 1 / N
        return probs
    for link in links:
        proba[link] += damping_factor / len(links)

    return proba

def sample_pagerank(corpus, damping_factor, n):
    """
    Estimate PageRank by sampling n pages from the random surfer Markov chain.
    """
    current = random.choice(list(corpus.keys()))
    counts = {}
    for p in corpus:
        counts[p] = 0

    counts[current] += 1

    for _ in range(n - 1):
        probs = transition_model(corpus, current, damping_factor)
        # weighted random choice
        pages = list(probs.keys())
        weights = list(probs.values())
        current = random.choices(pages, weights=weights, k=1)[0]
        counts[current] += 1
    ranks = {}
    for p in corpus:
        ranks[p] = counts[p] / n
    return ranks


def iterate_pagerank(corpus, damping_factor):
    """
    Compute PageRank by iterating the formula until convergence.
    """
    N = len(corpus)
    ranks = {}
    for p in corpus:
        ranks[p] = 1 / N
    while True:
        new_ranks = {}
        for p in corpus:
            total = 0
            for i in corpus:
                links = corpus[i]
                if len(links) == 0:
                    total += ranks[i] / N
                elif p in links:
                    total += ranks[i] / len(links)

            new_ranks[p] = (1 - damping_factor) / N + damping_factor * total
        converged = True
        for p in corpus:
            if abs(new_ranks[p] - ranks[p]) > 0.001:
                converged = False
                break
        ranks = new_ranks
        if converged:
            break

    return ranks


if __name__ == "__main__":
    main()
