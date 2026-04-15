import sys
import copy

backtrack_calls = 0
backtrack_failures = 0

def parse_board(filename):
    board = []
    with open(filename) as f:
        for line in f:
            line = line.strip()
            if line:
                board.append([int(c) for c in line])
    return board

def get_peers(r, c):
    peers = set()
    for i in range(9):
        if i != c:
            peers.add((r, i))
        if i != r:
            peers.add((i, c))
    br, bc = 3 * (r // 3), 3 * (c // 3)
    for i in range(br, br + 3):
        for j in range(bc, bc + 3):
            if (i, j) != (r, c):
                peers.add((i, j))
    return peers

def board_to_domains(board):
    domains = {}
    for r in range(9):
        for c in range(9):
            if board[r][c] != 0:
                domains[(r, c)] = {board[r][c]}
            else:
                domains[(r, c)] = set(range(1, 10))
    return domains

def ac3(domains):
    queue = []
    for r in range(9):
        for c in range(9):
            for peer in get_peers(r, c):
                queue.append(((r, c), peer))

    while queue:
        (xi, xj) = queue.pop(0)
        if revise(domains, xi, xj):
            if len(domains[xi]) == 0:
                return False
            for peer in get_peers(xi[0], xi[1]):
                if peer != xj:
                    queue.append((peer, xi))
    return True

def revise(domains, xi, xj):
    revised = False
    for val in set(domains[xi]):
        if domains[xj] == {val}:
            domains[xi].discard(val)
            revised = True
    return revised

def select_unassigned(domains, assignment):
    unassigned = [(r, c) for r in range(9) for c in range(9) if (r, c) not in assignment]
    return min(unassigned, key=lambda var: len(domains[var]))

def forward_check(domains, var, value, assignment):
    new_domains = copy.deepcopy(domains)
    new_domains[var] = {value}
    for peer in get_peers(var[0], var[1]):
        if peer not in assignment:
            new_domains[peer].discard(value)
            if len(new_domains[peer]) == 0:
                return None
    return new_domains

def backtrack(assignment, domains):
    global backtrack_calls, backtrack_failures
    backtrack_calls += 1

    if len(assignment) == 81:
        return assignment

    var = select_unassigned(domains, assignment)

    for value in sorted(domains[var]):
        new_domains = forward_check(domains, var, value, assignment)
        if new_domains is not None:
            assignment[var] = value
            result = backtrack(assignment, new_domains)
            if result is not None:
                return result
            del assignment[var]

    backtrack_failures += 1
    return None

def solve(filename):
    global backtrack_calls, backtrack_failures
    backtrack_calls = 0
    backtrack_failures = 0

    board = parse_board(filename)
    domains = board_to_domains(board)

    if not ac3(domains):
        print("No solution after AC-3.")
        return

    assignment = {}
    for r in range(9):
        for c in range(9):
            if len(domains[(r, c)]) == 1:
                assignment[(r, c)] = next(iter(domains[(r, c)]))

    result = backtrack(assignment, domains)

    if result is None:
        print("No solution found.")
    else:
        print(f"Solution for {filename}:")
        for r in range(9):
            row = ""
            for c in range(9):
                row += str(result[(r, c)])
                if c in [2, 5]:
                    row += " "
            print(row)
            if r in [2, 5]:
                print()
        print(f"\nBACKTRACK calls: {backtrack_calls}")
        print(f"BACKTRACK failures: {backtrack_failures}")
        print("-" * 40)

if __name__ == "__main__":
    files = sys.argv[1:] if len(sys.argv) > 1 else ["easy.txt", "medium.txt", "hard.txt", "expert.txt"]
    for f in files:
        solve(f)
