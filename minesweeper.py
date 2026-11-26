import itertools
import random


class Minesweeper():
    """
    Minesweeper game representation
    """

    def __init__(self, height=8, width=8, mines=8):

        # Set initial width, height, and number of mines
        self.height = height
        self.width = width
        self.mines = set()

        # Initialize an empty field with no mines
        self.board = []
        for i in range(self.height):
            row = []
            for j in range(self.width):
                row.append(False)
            self.board.append(row)

        # Add mines randomly
        while len(self.mines) != mines:
            i = random.randrange(height)
            j = random.randrange(width)
            if not self.board[i][j]:
                self.mines.add((i, j))
                self.board[i][j] = True

        # At first, player has found no mines
        self.mines_found = set()

    def print(self):
        """
        Prints a text-based representation
        of where mines are located.
        """
        for i in range(self.height):
            print("--" * self.width + "-")
            for j in range(self.width):
                if self.board[i][j]:
                    print("|X", end="")
                else:
                    print("| ", end="")
            print("|")
        print("--" * self.width + "-")

    def is_mine(self, cell):
        i, j = cell
        return self.board[i][j]

    def nearby_mines(self, cell):
        """
        Returns the number of mines that are
        within one row and column of a given cell,
        not including the cell itself.
        """

        # Keep count of nearby mines
        count = 0

        # Loop over all cells within one row and column
        for i in range(cell[0] - 1, cell[0] + 2):
            for j in range(cell[1] - 1, cell[1] + 2):

                # Ignore the cell itself
                if (i, j) == cell:
                    continue

                # Update count if cell in bounds and is mine
                if 0 <= i < self.height and 0 <= j < self.width:
                    if self.board[i][j]:
                        count += 1

        return count

    def won(self):
        """
        Checks if all mines have been flagged.
        """
        return self.mines_found == self.mines


class Sentence():
    def __init__(self, cells, count):
        self.cells = set(cells)
        self.count = count

    def __eq__(self, other):
        return self.cells == other.cells and self.count == other.count

    def __str__(self):
        return f"{self.cells} = {self.count}"

    def known_mines(self):
        # if every cell in the sentence is a mine, return them all
        if self.count == len(self.cells) and self.count != 0:
            return set(self.cells)
        # otherwise we dont know for sure
        return set()

    def known_safes(self):
        # if count is zero then none of them are mines -> all safe
        if self.count == 0:
            return set(self.cells)
        return set()

    def mark_mine(self, cell):
        # if the cell is in this sentence, take it out and lower the count
        if cell in self.cells:
            self.cells.remove(cell)
            self.count = self.count - 1

    def mark_safe(self, cell):
        # if the cell is safe just remove it, count stays the same
        if cell in self.cells:
            self.cells.remove(cell)


class MinesweeperAI():
    def __init__(self, height=8, width=8):
        self.height = height
        self.width = width
        self.moves_made = set()
        self.mines = set()
        self.safes = set()
        self.knowledge = []

    def mark_mine(self, cell):
        self.mines.add(cell)
        for sentence in self.knowledge:
            sentence.mark_mine(cell)

    def mark_safe(self, cell):
        self.safes.add(cell)
        for sentence in self.knowledge:
            sentence.mark_safe(cell)

    def add_knowledge(self, cell, count):
        self.moves_made.add(cell)


        self.mark_safe(cell)

        neighbors = set()
        for i in range(cell[0] - 1, cell[0] + 2):
            for j in range(cell[1] - 1, cell[1] + 2):
                if (i, j) == cell:
                    continue
                if i >= 0 and i < self.height and j >= 0 and j < self.width:
                    neighbors.add((i, j))
        unknown = set()
        known_mines_nearby = 0
        for n in neighbors:
            if n in self.mines:
                known_mines_nearby = known_mines_nearby + 1
            elif n in self.safes:
                pass  # skip safes
            else:
                unknown.add(n)

        new_count = count - known_mines_nearby

        if len(unknown) > 0:
            self.knowledge.append(Sentence(unknown, new_count))

        keep_going = True
        while keep_going == True:
            keep_going = False
            for sentence in self.knowledge:
                safes_found = sentence.known_safes()
                for s in safes_found:
                    if s not in self.safes:
                        self.mark_safe(s)
                        keep_going = True

                mines_found = sentence.known_mines()
                for m in mines_found:
                    if m not in self.mines:
                        self.mark_mine(m)
                        keep_going = True
            clean = []
            for sentence in self.knowledge:
                if len(sentence.cells) > 0:
                    clean.append(sentence)
            self.knowledge = clean
            new_ones = []
            for s1 in self.knowledge:
                for s2 in self.knowledge:
                    if s1 == s2:
                        continue
                    # is s1 a subset of s2?
                    is_subset = True
                    for c in s1.cells:
                        if c not in s2.cells:
                            is_subset = False
                            break
                    if is_subset == True and len(s1.cells) < len(s2.cells):
                        diff_cells = set()
                        for c in s2.cells:
                            if c not in s1.cells:
                                diff_cells.add(c)
                        diff_count = s2.count - s1.count
                        if len(diff_cells) > 0:
                            cand = Sentence(diff_cells, diff_count)
                            already = False
                            for k in self.knowledge:
                                if k == cand:
                                    already = True
                                    break
                            for k in new_ones:
                                if k == cand:
                                    already = True
                                    break
                            if already == False:
                                new_ones.append(cand)
                                keep_going = True

            for s in new_ones:
                self.knowledge.append(s)

    def make_safe_move(self):
        for cell in self.safes:
            if cell not in self.moves_made:
                return cell
        return None

    def make_random_move(self):
        options = []
        for i in range(self.height):
            for j in range(self.width):
                c = (i, j)
                if c in self.moves_made:
                    continue
                if c in self.mines:
                    continue
                options.append(c)
        if len(options) == 0:
            return None
        return random.choice(options)