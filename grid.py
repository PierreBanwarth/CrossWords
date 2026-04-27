import random, requests, json
import word
Longueur = 10
Largeur = 10

UNSET_VALUE = -1
BLACK_VALUE = 1
black_cell_percentage = 0.15

def create_grid():
    grid = []
    for i in range(Longueur):
        row = []
        for j in range(Largeur):
            row.append(-1)
        grid.append(row)
    return grid

def set_black_cells_first_edit(grid):
    # Placer les cellules noires de manière aléatoire
    # ne doivent pas etre cote a cote
    # minimum une cellule noire par ligne et une cellule noire par colonne
    test = [i for i in range(Largeur)]
    random.shuffle(test)
    for i in range(Longueur):
        grid[i][test[i]] = BLACK_VALUE
def set_black_cells_second_edit(grid):
    # Placer le restes des céllules noires
    # une cellule noire ne peut pas etre placé a coté d'une autre cellule noire
    # on doit atteindre le pourcentage de cellules noires défini
    total_cells = Longueur * Largeur
    current_black_cells = sum(row.count(BLACK_VALUE) for row in grid)
    target_black_cells = int(total_cells * black_cell_percentage)

    while current_black_cells < target_black_cells:
        x = random.randint(0, Longueur - 1)
        y = random.randint(0, Largeur - 1)

        if grid[x][y] == UNSET_VALUE:
            # Vérifier les cellules adjacentes
            adjacent_cells = [
                (x-1, y), (x+1, y), (x, y-1), (x, y+1)
            ]
            if all(0 <= ax < Longueur and 0 <= ay < Largeur and grid[ax][ay] != BLACK_VALUE for ax, ay in adjacent_cells):
                grid[x][y] = BLACK_VALUE
                current_black_cells += 1

def place_word(grid, word, x, y, direction):
    print(word)
    if direction == 'horizontal':
        if y + len(word) > Largeur:
            raise ValueError("Le mot dépasse les limites de la grille.")
        for i in range(len(word)):
            if grid[x][y + i] != BLACK_VALUE:
                raise ValueError("La cellule est noire.")
            elif grid[x][y + i] == UNSET_VALUE or grid[x][y + i] == word[i]:
                grid[x][y + i] = word[i]
            else:
                raise ValueError("La cellule est déjà occupée ou noire. ou le mot n'est pas compatible avec les lettres déjà présentes.")
            
    elif direction == 'vertical':
        if x + len(word) > Longueur:
            raise ValueError("Le mot dépasse les limites de la grille.")
        for i in range(len(word)):
            if grid[x + i][y] == BLACK_VALUE:
                raise ValueError("La cellule est noire.")
            elif grid[x + i][y] == UNSET_VALUE or grid[x + i][y] == word[i]:
                grid[x + i][y] = word[i]
            else:
                raise ValueError("La cellule est déjà occupée ou noire. ou le mot n'est pas compatible avec les lettres déjà présentes.")
            
def is_grid_full(grid):
    for row in grid:
        for cell in row:
            if cell == UNSET_VALUE:
                return False
    return True    

def take_random_word_by_length(words, length):
    return random.choice(words[length])

def fill_grid_with_words(grid, words):
    list_of_placements =  get_position_to_start_word(grid)

    while not is_grid_full(grid):
        display_grid(grid)  # Afficher la grille après chaque placement de mot
        # take only the key of the dictionary
        test = list_of_placements.pop(0)
        x, y, direction, taille = test

        print(f"Tentative de placer un mot à ({x}, {y}) de taille {taille} dans la direction {direction}.")
        try:
            word = take_random_word_by_length(words, taille)
            place_word(grid, word, x, y, direction)
            words[taille].remove(word)  # Retirer le mot de la liste pour éviter les doublons
            
        except ValueError as e:
            print(f"Échec du placement du mot : {e}. Tentative d'un autre...")
            continue  # Si le placement échoue, essayer un autre mot ou une autre position

def get_size_of_word(grid, x,y, direction):
    size = 0
    if direction == 'horizontal':
        while y + size < Largeur and grid[x][y + size] != BLACK_VALUE:
            size += 1 
    elif direction == 'vertical':
        while x + size < Longueur and grid[x + size][y] != BLACK_VALUE:
            size += 1
    return size

def create_dict_by_length(filename):
    json_file = json.load(open(filename))
    dict_by_length = {}
    for key, value in json_file.items():
        if dict_by_length.get(len(key)) is None:
            dict_by_length[len(key)] = [key]
        else:
            dict_by_length[len(key)].append(key)
    return dict_by_length

def display_grid(grid):
    print('---------------------------')
    # afficher les index en hauteur et en largeur
    # ajouter des séparateurs et des marges pour avoir un carré bien aligné
    print('   ' + ' '.join(f'{j:2}' for j in range(Largeur)))
    for i in range(Longueur):
        print(f'{i:2} ' + ' '.join(f'{cell if cell != UNSET_VALUE else ".":2}' for cell in grid[i]))
    
    

def get_cell_list(grid):
    cell_list = []
    for i in range(Longueur):
        for j in range(Largeur):
            cell_list.append((i, j))
    return cell_list

def get_position_to_start_word(grid):
    cell_list = get_cell_list(grid)
    # Prendre toute les positions en bas et a gauche des cellules noires
    # Ajout de la direction pour chaque position
    positions = []
    for (i, j) in cell_list:
        if grid[i][j] == BLACK_VALUE:
            for dx, dy in [(0, 1), (1, 0)]:  # gauche et Bas
                ni, nj = i + dx, j + dy
                if 0 <= ni < Longueur and 0 <= nj < Largeur and grid[ni][nj] == UNSET_VALUE:
                    direction = 'horizontal' if dx == 0 else 'vertical'
                    positions.append((ni, nj, direction, get_size_of_word(grid, ni, nj, direction)))
    return positions

def main():
    print("Bienvenue dans le générateur de grilles de mots croisés !")
    dictionnaire = create_dict_by_length('dict.json')

    grid = create_grid()

    set_black_cells_first_edit(grid)
    display_grid(grid)
    set_black_cells_second_edit(grid)
    display_grid(grid)
    positions = get_position_to_start_word(grid)
    print(positions)
    fill_grid_with_words(grid, dictionnaire)
    display_grid(grid)

if __name__ == "__main__":    
    main()