import pyray as rl
from game.level import Level
from engine.camera import PlayerCamera
from engine.mesh_builder import MeshBuilder

# Config de janela
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 600
TARGET_FPS = 1000

def main():
    # Inicia a janela usando RAYLIB
    rl.init_window(SCREEN_WIDTH, SCREEN_HEIGHT, "Tower of Nume")
    rl.set_target_fps(TARGET_FPS)

    #Carrega a Matriz do Jogo (Mapa)
    level = Level()
    spawn_x, spawn_y, spawn_z = level.get_spawn_position()

    #Construi a geometria 3D a partir da matriz level
    mesh_builder = MeshBuilder(level.grid)

    #Inicializa a Camera no spawn
    player_camera = PlayerCamera(spawn_x, spawn_y, spawn_z)

    #Esconde o cursor maldito
    rl.disable_cursor()

    #Loop principal do jooj
    while not rl.window_should_close():

        #1 Atualização da lógica (inputs fisica)
        player_camera.update(level)

        #2 Renderização (Draw Call)
        rl.begin_drawing()
        rl.clear_background(rl.RAYWHITE)

        rl.begin_mode_3d(player_camera.cam)

        #Render do mapa
        rl.draw_grid(20, 1.0)
        mesh_builder.draw()

        rl.end_mode_3d() #fim da render

        #UI - DESENHO CROSSHAIR (Place Holder)
        rl.draw_circle(SCREEN_WIDTH//2, SCREEN_HEIGHT//2, 3, rl.RAYWHITE)

        #DEBUG - FPS E COORDENADAS
        rl.draw_fps(10, 10)
        pos = player_camera.get_position()
        rl.draw_text(f"Pos X: {pos.x:.2f} Z:{pos.z:.2f}", 10, 40, 20, rl.RAYWHITE)

        #Texto teste
        #rl.draw_text("O inicio de uma nova jornada!", 200, 162, 20, rl.RAYWHITE)

        rl.end_drawing()

    # Fechar janela
    rl.close_window()

if __name__ == "__main__":
    main()