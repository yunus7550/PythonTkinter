def read_menu(file='menu.txt'):
    menu = {}
    try:
        with open(file, 'r') as f:
            lines = f.readlines()
        current_category = None
        for line in lines:
            line = line.strip()
            if line.startswith('#'):
                current_category = line[1:].strip()
                menu[current_category] = []
            elif line:
                parts = line.rsplit('RM', 1)
                item = parts[0].strip()
                price = float(parts[1].strip())
                menu[current_category].append((item, price))
    except FileNotFoundError:
        print("menu.txt not found!")
    return menu
