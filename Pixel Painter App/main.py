from tkinter import filedialog
import pygame

pygame.init()

screen = pygame.display.set_mode((900, 720))
pygame.display.set_caption("Pixel Painter App")
screen_rect = screen.get_rect()
clock = pygame.time.Clock()

monocraft = pygame.font.Font(pygame.font.match_font("Monocraft"))

# Pixel Class
class Pixel(pygame.Rect):
    pixel_array = []

    @staticmethod
    def draw_pixels(surface: pygame.Surface):
        for pixel in Pixel.pixel_array:
            pygame.draw.rect(surface, pixel.color, pixel.rect)        

    def __init__(self, rect: pygame.Rect, color: pygame.Color):
        Pixel.pixel_array.append(self)

        self.rect = pygame.Rect(rect)
        self.x = self.rect.x
        self.y = self.rect.y
        self.pixel_size = self.rect.width
        self.color = color

class WafflePixel():
    def __init__(self, waffle, rect: pygame.Rect, color):
        self.waffle = waffle
        self.rect = pygame.Rect(rect)
        self.color = color

class Waffle():
    def __init__(self, size: int, rows: int, columns: int, pos: tuple[int, int], dx: int = 0, dy: int = 0, color: str = "white", border: int = 2):
        self.pixel_size = size
        self.num_cols = columns
        self.num_rows = rows
        self.col_spacing = dx
        self.row_spacing = dy
        self.border_Width = border
        self.pixels: list[WafflePixel] = []
        self.pos = pos
        self.default_color = color
        self.palettes = ["default", "fire", "water", "nature", "pastel"]

        for y in range(self.num_rows):
            for x in range(self.num_cols):
                pos = (x * (self.pixel_size + self.col_spacing) + self.pos[0], y * (self.pixel_size + self.row_spacing) + self.pos[1])
                self.pixels.append(WafflePixel(self, (pos, (self.pixel_size, self.pixel_size)), self.default_color))

    def shift_hotbar(self, color):
        match = -1
        for i in range(self.num_cols):
            if self.pixels[i].color == color:
                match = i
                break

        if match > -1:
            self.switch_pixels(0, match)
        else:
            i = 0
            for i in range(self.num_cols - 1):
                p = self.num_cols - i - 1
                self.pixels[p].color = self.pixels[p - 1].color
            
            self.pixels[0].color = color
            
    def switch_pixels(self, pixel1: int, pixel2: int):
        color = self.pixels[pixel1].color
        self.pixels[pixel1].color = self.pixels[pixel2].color
        self.pixels[pixel2].color = color

    def set_palette(self, palette: str):
        if palette == "default":
            for i in range(self.num_cols * 2):
             self.pixels[i + self.num_cols].color = pygame.Color.from_hsva((360 / (self.num_cols * 2) * i, 100, 100, 100))
        
            for i in range(colors.num_cols):
                self.pixels[i + self.num_cols * 3].color = pygame.Color.from_hsva(0, 0, 100 / (self.num_cols - 1) * i, 100)
    
        if palette == "fire":
            for i in range(self.num_cols * 3):
                self.pixels[i + self.num_cols].color = pygame.Color.from_hsva(30 * (i // self.num_cols), 100, 100 - 100 / (self.num_cols) * (i % self.num_cols + 1), 100)
        
        if palette == "water":
            for i in range(self.num_cols * 3):
                self.pixels[i + self.num_cols].color = pygame.Color.from_hsva(30 * (i // self.num_cols) + 180, 100 - 100 / (self.num_cols) * (i % self.num_cols + 1), 100)

        if palette == "nature":
            for i in range(self.num_cols):
                self.pixels[i + self.num_cols].color = pygame.Color.from_hsva(30 * (i // self.num_cols) + 90, 100 - 100 / (self.num_cols) * (i % self.num_cols + 1), 100)
            
            for i in range(self.num_cols):
                self.pixels[i + self.num_cols * 2].color = pygame.Color.from_hsva(30 * (i // self.num_cols) + 90, 100, 100 - 100 / (self.num_cols) * (i % self.num_cols + 1))

            for i in range(self.num_cols):
                self.pixels[i + self.num_cols * 3].color = pygame.Color.from_hsva(15 * (i // self.num_cols) + 45, 100, 100 - 100 / (self.num_cols) * (i % self.num_cols + 1))

        if palette == "pastel":
            for i in range(self.num_cols * 3):
                self.pixels[i + self.num_cols].color = pygame.Color.from_hsva(360 / (self.num_cols * 3) * i, 50, 100)

    def draw_waffle(self, surface: pygame.Surface):
        for pixel in self.pixels:
            pygame.draw.rect(surface, pixel.color, pixel.rect)
            pygame.draw.rect(surface, "black", pixel.rect, self.border_Width)

click = False

# Top Menu
show_menu = False
menu_button = -1
menu_item = -1
menubar = pygame.Rect(0, 0, screen_rect.width, screen_rect.bottom - 660)
menu_label = {
    "File": ["Open", "Save"],
    "Edit": ["Fill", "Clear"],
    "View": ["Grid"],
}

def menu_function(button: str, item: str):
    global show_grid, canvas_size
    if button == "File":
        if item == "Open":
            print("Sorry, this feature is currently a work in progress.")
            file = filedialog.askopenfilename(title="Open File", filetypes=[["Image Files", [".png", ".jpeg", ".bmp"]]])
            print(file)
            if file:
                image = pygame.image.load(file)
                canvas_size = (image.width // pixel_size, image.height // pixel_size)
                draw_canvas(canvas_size)
                for y in range(canvas_size[1]):
                    for x in range(canvas_size[0]):
                        Pixel.pixel_array[y * canvas_size[1] + x].color = image.get_at((x * pixel_size, y * pixel_size))
        elif item == "Save":
            file = filedialog.asksaveasfilename(title="Save File", filetypes=[["Image Files", [".png", ".jpeg", ".bmp"]]])
            if file:
                pygame.image.save(screen.subsurface(canvas_rect), file)
    elif button == "Edit":
        if item == "Fill":
            for pixel in Pixel.pixel_array:
                pixel.color = current_color
        elif item == "Clear":
            for pixel in Pixel.pixel_array:
                pixel.color = "white"
    elif button == "View":
        if item == "Grid":
            show_grid = not show_grid

# Side Panel
brush_pos = 30
brush_size = 1
brush_types = ["Square", "Line", "Box", "Eraser", "Picker"]
brush_type = -1

sidebar = pygame.Rect((menubar.bottomleft), (screen_rect.right - 660, screen_rect.height - menubar.height))
color_box = pygame.Rect(sidebar.left, sidebar.height * 0.75, sidebar.width - 12, 90)
color_box.centerx = sidebar.centerx
colors = Waffle(21, 4, 10, color_box.topleft, 2, 2, color="lightgray")
color_palette = 0

def pick_color(pixel: WafflePixel):
    global current_color
    current_color = pixel.color
    colors.shift_hotbar(current_color)

# Canvas
text_input = False
input_key = ""
size_textbox = -1    
show_grid = False
pixel_size = 15
current_color = "white"
canvas_window = pygame.Rect(sidebar.topright, (660, 660))
canvas_size = [canvas_window.height // pixel_size] * 2
canvas_rect = pygame.Rect(canvas_window.topleft, (canvas_size[0] * pixel_size, canvas_size[1] * pixel_size))
canvas_rect.center = canvas_window.center

line_start = 0
line_preview = None
def draw(pixel: Pixel):
    global current_color, click, line_start, line_preview, mouse_pos
    if brush_type == 0:
        if click:
            pixel.color = current_color

    if brush_type == 1:
        if click:
            click = False
            if not (line_start or line_preview):
                line_start = pixel
                line_preview = pygame.Surface((abs(mouse_pos[0] - line_start.left), abs(mouse_pos[1] - line_start.top )))
                line_preview.fill(current_color)
            else:
                line_rect = pygame.Rect(line_start.rect.topleft, (pixel.pixel_size, line_preview.height) if line_preview.height >= line_preview.width else (line_preview.width, pixel.pixel_size))
                
                for pixel in Pixel.pixel_array:
                    if pixel.rect.colliderect(line_rect):
                        pixel.color = current_color
                line_start = 0
                line_preview = None

    if brush_type == 2:
        if click:
            click = False
            if not (line_start or line_preview):
                line_start = pixel
                line_preview = pygame.Surface((abs(mouse_pos[0] - line_start.left), abs(mouse_pos[1] - line_start.top)))
                line_preview.fill(current_color)
            else:
                for pixel in Pixel.pixel_array:
                    if pixel.rect.colliderect(line_preview.get_rect(topleft=line_start.topleft)):
                        pixel.color = current_color
                line_start = 0
                line_preview = None

    if brush_type == 3:
            if click:
                pixel.color = "white"

    if brush_type == 4:
        if click:
            click = False
            current_color = pixel.color

def draw_canvas(size: tuple[int, int]):
    global canvas_rect, brush_type, line_start, line_preview
    brush_type = 1
    line_start = 0
    line_preview = None
    canvas_rect = pygame.Rect(canvas_window.topleft, (size[0] * pixel_size, size[1] * pixel_size))
    canvas_rect.center = canvas_window.center
    Pixel.pixel_array.clear()
    for y in range(size[1]):
        for x in range(size[0]):
            pos = ((x * pixel_size) + canvas_rect.left, (y * pixel_size) + canvas_rect.top)
            Pixel((pos, (pixel_size, pixel_size)), "white")

draw_canvas(canvas_size)
pick_color(colors.pixels[colors.num_cols * 3 + 1])

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            click = True
        if event.type == pygame.MOUSEBUTTONUP:
            click = False
        if event.type == pygame.KEYDOWN:
            if text_input:
                input_key = event.key
            else:
                key = pygame.key.name(event.key)
                if key.isdigit():
                    current_color = colors.pixels[int(key)].color
                elif event.key == pygame.K_EQUALS or event.key == pygame.K_KP_PLUS:
                    color_palette = min(len(colors.palettes) - 1, color_palette + 1)
                elif event.key == pygame.K_MINUS or event.key == pygame.K_KP_MINUS:
                    color_palette = max(0, color_palette - 1)
                elif event.key == pygame.K_p:
                    brush_type = 0
                elif event.key == pygame.K_l:
                    brush_type = 1
                elif event.key == pygame.K_b:
                    brush_type = 2
                elif event.key == pygame.K_e:
                    current_color = "white"
                elif event.key == pygame.K_o:
                    brush_type = 4
                elif event.key == pygame.K_g:
                    show_grid = not show_grid
                elif event.key == pygame.K_s and event.mod & pygame.KMOD_CTRL:
                    menu_function(0, 1)    

    screen.fill("white")
    mouse_pos = pygame.mouse.get_pos()

    # Draw Canvas
    pygame.draw.rect(screen, "gray", canvas_window, 4)
    pygame.draw.rect(screen, "blue", ((canvas_rect.left - 2, canvas_rect.top - 2), (canvas_rect.width + 4, canvas_rect.height + 4)), 4)
    Pixel.draw_pixels(screen)

    # Canvas Logic
    for pixel in Pixel.pixel_array:
        if pixel.rect.collidepoint(mouse_pos):
            draw(pixel)

    if line_start or line_preview:
        line_preview = pygame.Surface(((abs(mouse_pos[0] - line_start.left) // pixel_size + 1) * pixel_size, (abs(mouse_pos[1] - line_start.top) // pixel_size + 1) * pixel_size))
        line_preview.fill(current_color)
        screen.blit(line_preview, line_start.rect)

    if show_grid:
        for i in range(canvas_size[0]):
            pygame.draw.line(screen, "black", (i * pixel_size + canvas_rect.left, canvas_rect.top), (i * pixel_size + canvas_rect.left, canvas_rect.bottom), 2)
        for i in range(canvas_size[1]):
            pygame.draw.line(screen, "black", (canvas_rect.left, i * pixel_size + canvas_rect.top), (canvas_rect.right, i * pixel_size + canvas_rect.top), 2)
    
    # Draw Sidebar
    pygame.draw.rect(screen, "black", sidebar, 4)

    # Sidebar Logic
    # Canvas Resizing
    text = monocraft.render("Canvas Size", False, "black")
    text_rect = text.get_rect(center=(sidebar.centerx, sidebar.height / 8 * 1.25))
    screen.blit(text, text_rect)

    text = monocraft.render("x", False, "black")
    text_rect = text.get_rect(midtop=(sidebar.centerx, sidebar.height / 8 * 1.5))
    screen.blit(text, text_rect)

    size_box = pygame.Rect(sidebar.left, sidebar.height / 8 * 1.5, sidebar.width * 0.75, 30)
    size_box.center = (text_rect.center)

    for i in range(2):
        size_rect = pygame.draw.rect(screen, "lightgray", (size_box.left if not i else size_box.right - 60, size_box.top, 60, 30))
        focused = False
        if size_rect.collidepoint(mouse_pos):
            focused = True
            if click:
                click = False
                text_input = True
                size_textbox = i
            
        if i == size_textbox:
            if input_key != "":
                key = pygame.key.name(input_key)

                if key.isdigit() and len(str(canvas_size[i])) < 2:
                    dimension = canvas_window.width if not i else canvas_window.height

                    if int(str(canvas_size[i]) + key) > 0 and int(str(canvas_size[i]) + key) <= dimension // pixel_size:
                        canvas_size[i] = int(str(canvas_size[i]) + key)
                elif input_key == pygame.K_BACKSPACE and len(str(canvas_size[i])) > 0:
                    canvas_size[i] = int(str(canvas_size[i])[:-1]) if str(canvas_size[i])[:-1] else 0

                input_key = ""

            if not size_rect.collidepoint(mouse_pos):
                focused = False
                text_input = False
                input_key = ""
                size_textbox = -1
                draw_canvas(canvas_size)
                
        pygame.draw.rect(screen, "gray" if focused and text_input else "lightgray", size_rect)
        pygame.draw.rect(screen, "black", size_rect, 2)
        
        text = monocraft.render(str(canvas_size[i]), False, "black")
        text_rect = text.get_rect(center=size_rect.center)
        screen.blit(text, text_rect)

    # Brush Slider
    text = monocraft.render(f"Brush Size:{brush_size:>2}", False, "black")
    text_rect = text.get_rect(center=(sidebar.centerx, sidebar.height / 8 * 2.25))
    screen.blit(text, text_rect)

    brush_slider = pygame.Rect((0, sidebar.height / 8 * 2.5), (sidebar.width * 0.75, 20))
    brush_slider.centerx = sidebar.centerx
    brush_knob = pygame.Rect((brush_pos, brush_slider.top), (brush_slider.width / 10, brush_slider.height))
    
    if brush_slider.collidepoint(mouse_pos) and click:
        brush_size = ((mouse_pos[0] - brush_slider.left) // brush_knob.width) + 1
        brush_pos = brush_slider.left + (brush_size - 1) * brush_knob.width
        brush_knob.clamp_ip(brush_slider)

    pygame.draw.rect(screen, "lightgray", brush_slider)
    pygame.draw.rect(screen, "darkgray", brush_knob)

    # Brush Type
    text = monocraft.render(f"Brush: {brush_types[brush_type]:<6}", False, "black")
    text_rect = text.get_rect(center=(sidebar.centerx, sidebar.height / 8 * 3.25))
    screen.blit(text, text_rect)

    for i in range(len(brush_types)):
        button_rect = pygame.draw.rect(screen, "gray" if brush_type == i else "lightgray", ((sidebar.width + 20) // 6 * i + 16, sidebar.height / 8 * 3.5, (sidebar.width - 8) // 6, (sidebar.width - 8) // 6))
        button_rect = pygame.draw.rect(screen, "black", button_rect, 2)
        
        if button_rect.collidepoint(mouse_pos) and click:
            click = False
            brush_type = i
            line_start = 0
            line_preview = None

    # Color Selection Box
    text = monocraft.render("Colors", False, "black")
    text_rect = text.get_rect(center=(sidebar.centerx, sidebar.height * 0.725))
    screen.blit(text, text_rect)

    color_box = pygame.Rect(sidebar.left, sidebar.height * 0.75, sidebar.width - 12, 90)
    color_box.centerx = sidebar.centerx
    colors.set_palette(colors.palettes[color_palette])

    for pixel in colors.pixels:
        if pixel.rect.collidepoint(mouse_pos) and click:
            click = False
            pick_color(pixel)

    colors.draw_waffle(screen)

    # Draw Menubar
    pygame.draw.rect(screen, "black", menubar, 4)

    # Menubar Logic
    for button in menu_label:
        b = list(menu_label.keys()).index(button)

        # Draw Menu Buttons
        button_rect = pygame.draw.rect(screen, "lightgray" if menu_button == b else "white", ((b * 80, 0), (80, menubar.height)))
        pygame.draw.rect(screen, "black", button_rect, 2)
        text = monocraft.render(button, False, "black")
        text_rect = text.get_rect(center=button_rect.center)
        screen.blit(text, text_rect)

        # Get Menubar Button CLicked
        if button_rect.collidepoint(mouse_pos) and click:
            click = False
            menu_button = b

            if not show_menu:
                show_menu = True

        # Show Menubar Button Menu
        if show_menu and b == menu_button:
            button_menu = pygame.draw.rect(screen, "black", (button_rect.bottomleft, (button_rect.width, 40 * len(menu_label.get(button, [])))))

            for item in menu_label.get(button, []):
                i =  menu_label.get(button, []).index(item)

                item_rect = pygame.draw.rect(screen, "black", ((button_menu.left, button_menu.top + i * 40), (button_menu.width, 40)), 2)
                item_focused = True if item_rect.collidepoint(mouse_pos) else False
                pygame.draw.rect(screen, "lightgray" if item_focused else "black", item_rect)
                text = monocraft.render(item, False, "black" if item_focused else "white")
                text_rect = text.get_rect(center=item_rect.center)
                screen.blit(text, text_rect)

                # Get Menubar Button Menu Item Clicked
                if item_rect.collidepoint(mouse_pos) and click:
                    click = False
                    menu_item = i
                    menu_function(button, item)

            if not (button_rect.collidepoint(mouse_pos) or button_menu.collidepoint(mouse_pos)): 
                show_menu = False
                menu_button = -1
                menu_item = -1

    pygame.display.flip()
    dt = clock.tick(60) / 1000

pygame.quit()