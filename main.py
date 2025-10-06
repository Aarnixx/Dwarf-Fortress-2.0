import pygame
import random

full_speed = []
half_speed = []
no_speed = []

def generate_improved_noise(width, height, granularity=8, jaggedness=1200):
    noise_map = [[0 for _ in range(width)] for _ in range(height)]
    top_of_range = float('-1000')
    bottom_of_range = float('1000')
    for y in range(height):
        for x in range(width):
            if x == 0 and y == 0:
                noise_map[y][x] = random.randint(-1000, 1000)
            elif y == 0:
                prev = noise_map[y][x - 1]
                noise_map[y][x] = prev + random.randint(-jaggedness // 2, jaggedness // 2)
            elif x == 0:
                prev = noise_map[y - 1][x]
                noise_map[y][x] = prev + random.randint(-jaggedness // 2, jaggedness // 2)
            else:
                if (x % granularity == 0 or y % granularity == 0):
                    neighbor_avg = (noise_map[y][x - 1] + noise_map[y - 1][x]) / 2.0
                    noise_map[y][x] = neighbor_avg + random.randint(-jaggedness, jaggedness)
                else:
                    neighbor_avg = (noise_map[y][x - 1] + noise_map[y - 1][x]) / 2.0
                    noise_map[y][x] = neighbor_avg + random.randint(-jaggedness // 2, jaggedness // 2)

            val = noise_map[y][x]
            top_of_range = max(top_of_range, val)
            bottom_of_range = min(bottom_of_range, val)

    diff = top_of_range - bottom_of_range
    if diff == 0:
        diff = 1

    for y in range(height):
        for x in range(width):
            noise_map[y][x] = (noise_map[y][x] - bottom_of_range) / diff

    noise_map = smooth_noise(noise_map, width, height)

    return noise_map

def smooth_noise(noise_map, width, height, passes=1):
    for _ in range(passes):
        new_map = [[0 for _ in range(width)] for _ in range(height)]
        for y in range(height):
            for x in range(width):
                neighbors = []
                for ny in range(max(0, y-1), min(height, y+2)):
                    for nx in range(max(0, x-1), min(width, x+2)):
                        neighbors.append(noise_map[ny][nx])
                new_map[y][x] = sum(neighbors) / len(neighbors)
        noise_map = new_map
    return noise_map

def display_terrain_map(noise_map, pixel_size=8, threshold=0.55):
    full_speed.clear()
    half_speed.clear()
    no_speed.clear()

    height = len(noise_map)
    width = len(noise_map[0])

    pygame.init()
    screen_width, screen_height = 800, 600
    screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("Dwarf Fortress 2.0")

    clock = pygame.time.Clock()

    map_surface = pygame.Surface((width, height))
    for y in range(height):
        for x in range(width):
            val = noise_map[y][x]
            if val < threshold:
                color = (110, 117, 46)  # Grass
            elif val < threshold + 0.1:
                color = (111, 163, 166)  # Shallow Water
            elif val < threshold + 0.2:
                color = (61, 133, 137)  # Deeper Water
            elif val < threshold + 0.3:
                color = (0, 64, 89)  # Deep Water
            else:
                color = (0, 25, 39)  # Abyss Water
            map_surface.set_at((x, y), color)

    minimap_width, minimap_height = 160, 120
    minimap_surface = pygame.transform.smoothscale(map_surface, (minimap_width, minimap_height))

    camera_x, camera_y = 0, 0

    font = pygame.font.SysFont(None, 24)
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                minimap_rect = pygame.Rect(screen_width - minimap_width - 10, 10, minimap_width, minimap_height)
                if minimap_rect.collidepoint(mx, my):
                    rel_x = mx - minimap_rect.x
                    rel_y = my - minimap_rect.y

                    target_x = int(rel_x * width / minimap_width)
                    target_y = int(rel_y * height / minimap_height)

                    camera_x = target_x * pixel_size - screen_width // 2
                    camera_y = target_y * pixel_size - screen_height // 2

        keys = pygame.key.get_pressed()
        scroll_speed = 8
        if keys[pygame.K_LEFT]:
            camera_x -= scroll_speed
        if keys[pygame.K_RIGHT]:
            camera_x += scroll_speed
        if keys[pygame.K_UP]:
            camera_y -= scroll_speed
        if keys[pygame.K_DOWN]:
            camera_y += scroll_speed

        max_camera_x = width * pixel_size - screen_width
        max_camera_y = height * pixel_size - screen_height
        camera_x = max(0, min(camera_x, max_camera_x))
        camera_y = max(0, min(camera_y, max_camera_y))

        screen.fill((0, 0, 0))

        full_speed.clear()
        half_speed.clear()
        no_speed.clear()

        start_x = camera_x // pixel_size
        start_y = camera_y // pixel_size
        end_x = min((camera_x + screen_width) // pixel_size + 1, width)
        end_y = min((camera_y + screen_height) // pixel_size + 1, height)

        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                val = noise_map[y][x]
                if val < threshold:
                    color = (110, 117, 46)
                    full_speed.append((x, y))
                elif val < threshold + 0.1:
                    color = (111, 163, 166)
                    half_speed.append((x, y))
                elif val < threshold + 0.2:
                    color = (61, 133, 137)
                    full_speed.append((x, y))
                elif val < threshold + 0.3:
                    color = (0, 64, 89)
                    half_speed.append((x, y))
                else:
                    color = (0, 25, 39)
                    no_speed.append((x, y))

                rect = pygame.Rect(x * pixel_size - camera_x, y * pixel_size - camera_y, pixel_size, pixel_size)
                pygame.draw.rect(screen, color, rect)

        minimap_rect = pygame.Rect(screen_width - minimap_width - 10, 10, minimap_width, minimap_height)
        pygame.draw.rect(screen, (30, 30, 30), minimap_rect)
        screen.blit(minimap_surface, minimap_rect.topleft)
        pygame.draw.rect(screen, (200, 200, 200), minimap_rect, 2)



        cam_rect_x = minimap_rect.x + (camera_x / (width * pixel_size)) * minimap_width
        cam_rect_y = minimap_rect.y + (camera_y / (height * pixel_size)) * minimap_height
        cam_rect_w = (screen_width / (width * pixel_size)) * minimap_width
        cam_rect_h = (screen_height / (height * pixel_size)) * minimap_height
        camera_rect = pygame.Rect(cam_rect_x, cam_rect_y, cam_rect_w, cam_rect_h)
        pygame.draw.rect(screen, (255, 0, 0), camera_rect, 2)

        mx, my = pygame.mouse.get_pos()
        tile_x = (mx + camera_x) // pixel_size
        tile_y = (my + camera_y) // pixel_size
        tile = (tile_x, tile_y)

        if tile in full_speed:
            tile_type = "Full Speed"
        elif tile in half_speed:
            tile_type = "Half Speed"
        elif tile in no_speed:
            tile_type = "No Speed"
        else:
            tile_type = "Nothing"

        info_text = font.render(f"Tile: {tile}, Type: {tile_type}", True, (255, 255, 255))
        screen.blit(info_text, (10, screen_height - 30))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    width, height = 500, 500
    noise_map = generate_improved_noise(width, height, granularity=12, jaggedness=7000)
    display_terrain_map(noise_map)
