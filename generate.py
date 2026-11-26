import sys

from crossword import *


class CrosswordCreator():

    def __init__(self, crossword):
        self.crossword = crossword
        self.domains = {
            var: self.crossword.words.copy()
            for var in self.crossword.variables
        }

    def letter_grid(self, assignment):
        letters = [
            [None for _ in range(self.crossword.width)]
            for _ in range(self.crossword.height)
        ]
        for variable, word in assignment.items():
            direction = variable.direction
            for k in range(len(word)):
                i = variable.i + (k if direction == Variable.DOWN else 0)
                j = variable.j + (k if direction == Variable.ACROSS else 0)
                letters[i][j] = word[k]
        return letters

    def print(self, assignment):
        letters = self.letter_grid(assignment)
        for i in range(self.crossword.height):
            for j in range(self.crossword.width):
                if self.crossword.structure[i][j]:
                    print(letters[i][j] or " ", end="")
                else:
                    print("█", end="")
            print()

    def save(self, assignment, filename):
        from PIL import Image, ImageDraw, ImageFont
        cell_size = 100
        cell_border = 2
        interior_size = cell_size - 2 * cell_border
        letters = self.letter_grid(assignment)

        img = Image.new(
            "RGBA",
            (self.crossword.width * cell_size,
             self.crossword.height * cell_size),
            "black"
        )
        font = ImageFont.truetype("assets/fonts/OpenSans-Regular.ttf", 80)
        draw = ImageDraw.Draw(img)

        for i in range(self.crossword.height):
            for j in range(self.crossword.width):
                rect = [
                    (j * cell_size + cell_border,
                     i * cell_size + cell_border),
                    ((j + 1) * cell_size - cell_border,
                     (i + 1) * cell_size - cell_border)
                ]
                if self.crossword.structure[i][j]:
                    draw.rectangle(rect, fill="white")
                    if letters[i][j]:
                        _, _, w, h = draw.textbbox((0, 0), letters[i][j], font=font)
                        draw.text(
                            (rect[0][0] + ((interior_size - w) / 2),
                             rect[0][1] + ((interior_size - h) / 2) - 10),
                            letters[i][j], fill="black", font=font
                        )

        img.save(filename)

    def solve(self):
        self.enforce_node_consistency()
        self.ac3()
        return self.backtrack(dict())

    def enforce_node_consistency(self):
        for var in self.crossword.variables:
            words_to_remove = []
            for word in self.domains[var]:
                if len(word) != var.length:
                    words_to_remove.append(word)
            for w in words_to_remove:
                self.domains[var].remove(w)

    def revise(self, x, y):
        overlap = self.crossword.overlaps[x, y]
        if overlap is None:
            return False

        xi = overlap[0]
        yi = overlap[1]
        revised = False

        domain_copy = []
        for w in self.domains[x]:
            domain_copy.append(w)

        for word_x in domain_copy:
            ok = False
            for word_y in self.domains[y]:
                if word_x[xi] == word_y[yi]:
                    ok = True
                    break
            if ok == False:
                self.domains[x].remove(word_x)
                revised = True

        return revised

    def ac3(self, arcs=None):
        if arcs is None:
            queue = []
            for x in self.crossword.variables:
                for y in self.crossword.neighbors(x):
                    queue.append((x, y))
        else:
            queue = []
            for a in arcs:
                queue.append(a)

        while len(queue) > 0:
            arc = queue.pop(0)
            x = arc[0]
            y = arc[1]
            if self.revise(x, y) == True:
                if len(self.domains[x]) == 0:
                    return False
                for z in self.crossword.neighbors(x):
                    if z != y:
                        queue.append((z, x))

        return True

    def assignment_complete(self, assignment):
        for var in self.crossword.variables:
            if var not in assignment:
                return False
        return True

    def consistent(self, assignment):
        seen = []
        for w in assignment.values():
            if w in seen:
                return False
            seen.append(w)

        # FIX: correct lengths
        for var in assignment:
            word = assignment[var]
            if len(word) != var.length:
                return False
        for var1 in assignment:
            for var2 in assignment:
                if var1 == var2:
                    continue
                overlap = self.crossword.overlaps[var1, var2]
                if overlap is None:
                    continue
                i = overlap[0]
                j = overlap[1]
                if assignment[var1][i] != assignment[var2][j]:
                    return False

        return True

    def order_domain_values(self, var, assignment):
        scored = []
        for word in self.domains[var]:
            count = 0
            for neighbor in self.crossword.neighbors(var):
                if neighbor in assignment:
                    continue
                overlap = self.crossword.overlaps[var, neighbor]
                if overlap is None:
                    continue
                i = overlap[0]
                j = overlap[1]
                for other in self.domains[neighbor]:
                    if word[i] != other[j]:
                        count = count + 1
            scored.append((word, count))
        n = len(scored)
        for a in range(n):
            for b in range(n - 1):
                if scored[b][1] > scored[b + 1][1]:
                    temp = scored[b]
                    scored[b] = scored[b + 1]
                    scored[b + 1] = temp

        result = []
        for pair in scored:
            result.append(pair[0])
        return result

    def select_unassigned_variable(self, assignment):
        best = None
        best_len = 99999
        best_deg = -1

        for var in self.crossword.variables:
            if var in assignment:
                continue
            d = len(self.domains[var])
            deg = len(self.crossword.neighbors(var))

            if d < best_len:
                best = var
                best_len = d
                best_deg = deg
            elif d == best_len and deg > best_deg:
                best = var
                best_deg = deg

        return best

    def backtrack(self, assignment):
        if self.assignment_complete(assignment) == True:
            return assignment

        var = self.select_unassigned_variable(assignment)

        for word in self.order_domain_values(var, assignment):
            assignment[var] = word
            if self.consistent(assignment) == True:
                result = self.backtrack(assignment)
                if result != None:
                    return result
            if var in assignment:
                del assignment[var]

        return None