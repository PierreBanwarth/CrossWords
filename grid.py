import random, requests, json
import word
Longueur = 5
Largeur = 5

UNSET_VALUE = -1
BLACK_VALUE = 1
black_cell_percentage = 0.15
selected_words = []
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
    if direction == 'horizontal':
        if y + len(word) > Largeur:
            raise ValueError("Le mot dépasse les limites de la grille.")
        for i in range(len(word)):
            if grid[x][y + i] == BLACK_VALUE:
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

def unset_word(grid, word, x, y, direction):
    if direction == 'horizontal':
        for i in range(len(word)):
            grid[x][y + i] = UNSET_VALUE
    elif direction == 'vertical':
        for i in range(len(word)):
            grid[x + i][y] = UNSET_VALUE

def fill_grid_with_words(grid, words):
    list_of_placements =  get_position_to_start_word(grid)
    #split the list of placements into two lists, one for horizontal and one for vertical
    horizontal_placements = [placement for placement in list_of_placements if placement[2] == 'horizontal']
    vertical_placements = [placement for placement in list_of_placements if placement[2] == 'vertical'] 
    # On prends la liste horizontal et on ajoute des mots.
    # Chaque fois qu'on ajoute un mot on vérifie que les mots verticaux formés sont dans le dictionnaire, si ce n'est pas le cas on enlève le mot et on essaye un autre mot.
    for (x, y, direction, size) in horizontal_placements:  
        word_to_place = take_random_word_by_length(words, size)
        try:
            place_word(grid, word_to_place, x, y, direction)
            if there_is_a_word_not_in_dictionary(grid, words):
                print("grille invalide, il y a un mot formé qui n'est pas dans le dictionnaire.")
                raise ValueError("Grille invalide")
                return False
        except ValueError as e:
            print(f"Erreur lors du placement du mot '{word_to_place}' à la position ({x}, {y}) en direction {direction}: {e}")
            # unset_word(grid, word_to_place, x, y, direction)
            return False
    
    return True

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

def get_all_words_formed_in_grid_column(grid):
    # Parcourir la grille pour trouver les mots verticaux
    # On veut prendre uniquement les mots complets formés entre des cellules noires ou les bords de la grille
    # un mot doit avoir plus de deux lettres.
    # on check toutes les positions de black cell et on prend les mots formés a gauche et a droite de la black cell pour les mots horizontaux et en haut et en bas pour les mots verticaux
    # si il ya des espaces vides entre les lettres on n'ajoute pas le mots a la liste des mots formés
    # on ne verifie que en bas et a gauche du mot.
    column = get_all_collumn_word(grid)
    words = []
    for word in column:
        subwords = word.split('-')

        for subword in subwords:
            if(len(subword) >= 2 and '_' not in subword):
                words.append(subword)
    return words

def get_all_partial_words_of_grid(grid):
    column = get_all_collumn_word(grid)
    words = []
    for word in column:
        subwords = word.split('-')

        for subword in subwords:
            if(len(subword) >= 2 and '_' in subword):
                #on split sur "_" et on supprime les parties vides
                parts = subword.split('_')
                for part in parts:
                    if len(part) >= 2:
                        words.append((part,len(subword)))
    return words


def get_all_collumn_word(grid):
    # Je veux un _ si c'est vide
    # un - si c'est une black cell
    collumn_words = []
    for j in range(Largeur):
        collumn_word = ''
        for i in range(Longueur):
            if grid[i][j] == BLACK_VALUE:
                collumn_word += '-'
            elif grid[i][j] == UNSET_VALUE:
                collumn_word += '_'
            else:
                collumn_word += grid[i][j]
        collumn_words.append(collumn_word)
    return collumn_words



def there_is_a_word_not_in_dictionary(grid, dictionary):
    words_formed = get_all_words_formed_in_grid_column(grid)
    parts_of_words_formed = get_all_partial_words_of_grid(grid)
    
    print(words_formed)
    print(parts_of_words_formed)
    incompatible_grid = False
    for word in words_formed:
        if word not in dictionary[len(word)]:
            print(f"Le mot '{word}' formé dans la grille n'est pas dans le dictionnaire.")
            incompatible_grid =  True

    for word in parts_of_words_formed:
        part = word[0]
        length = word[1]
        founded = False
        for complete_word in dictionary[length]:
            if part in complete_word:
                founded = True
                break
        if not founded:
            print(f"Le mot partiel '{word}' formé dans la grille n'est pas dans le dictionnaire.")
            incompatible_grid = True
    return incompatible_grid

def display_grid(grid):
    print('---------------------------')
    # afficher les index en hauteur et en largeur
    # ajouter des séparateurs et des marges pour avoir un carré bien aligné
    # chaque case fait trois caracteres de large pour avoir de la place pour les lettres et les séparateurs
    print('   ' + ' '.join(f'{j:3}' for j in range(Largeur)))
    for i in range(Longueur):
        row_display = f'{i:3} '  # Afficher l'index de la ligne
        for j in range(Largeur):
            if grid[i][j] == BLACK_VALUE:
                row_display += ' # '  # Cellule noire
            elif grid[i][j] == UNSET_VALUE:
                row_display += ' . '  # Cellule non définie
            else:
                row_display += f' {grid[i][j]} '  # Lettre du mot
        print(row_display)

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
                    size = get_size_of_word(grid, ni, nj, direction)
                    if size >= 2:  # On ne prend que les positions où le mot formé peut avoir plus de 2 lettres
                        positions.append((ni, nj, direction, size))
    return positions



def main():
    print("Bienvenue dans le générateur de grilles de mots croisés !")
    dictionnaire = create_dict_by_length('dict.json')
    grid_table = []
    result = 0
    for _ in range(10000):
        grid = create_grid()
        set_black_cells_first_edit(grid)
        display_grid(grid)
        set_black_cells_second_edit(grid)
        display_grid(grid)
        positions = get_position_to_start_word(grid)
        if fill_grid_with_words(grid, dictionnaire):   
            result += 1
            print(f"Grille valide trouvée ! Nombre de grilles valides trouvées : {result}")
            grid_table.append(grid)
    print(f"Nombre total de grilles valides trouvées : {result}")
    display_grid(grid)
    # dump grid table to json file
    with open('grid_table.json', 'w+') as f:
        json.dump(grid_table, f)
    # print grid in text file
    with open('grid_table.txt', 'w+') as f:
        for grid in grid_table:
            for row in grid:
                f.write(''.join(str(cell) for cell in row) + '\n')
            f.write('\n')

if __name__ == "__main__":    
    main()