import pyray as rl
import numpy as np

class MeshBuilder:
    def __init__(self, level_grid):
        #Pega a matriz NumPy do level, calcula a geometria (evita de ler a matriz a cada frame)
        self.blocks = [] #Guarda tipo posição_Vector3
        self.wall_positions = []
        self.wall_size = 1.0
        self.wall_color = rl.DARKGRAY #placeholder da textura

        self.build_mesh(level_grid)

    def build_mesh(self, grid):
        # Constroi os meshs Y, Z, X
        coords = np.argwhere(grid > 0)

        for y, z, x in coords:
            block_type = grid[y, z, x]
            if block_type == 9: # Ignora o spawn
                continue
            
            # O centro do bloco. Para cubos/cilindros o Raylib desenha a partir do centro.
            pos = rl.Vector3(float(x), float(y) + 0.5, float(z))
            
            # Para a rampa e desenho manual, guarda a base inferior esquerda
            base_pos = rl.Vector3(float(x) - 0.5, float(y), float(z) - 0.5)
            
            self.blocks.append((block_type, pos, base_pos))
    def draw_ramp(self, base_pos):
        #Desenha a rampa subindo o eixo +Z usando triangulos manuais
        x, y, z = base_pos.x, base_pos.y, base_pos.z
        
        # Vértices da Rampa
        # Base Inferior (z)
        v_bl = rl.Vector3(x, y, z)           # Bottom Left
        v_br = rl.Vector3(x + 1.0, y, z)     # Bottom Right
        # Base Superior (z + 1, altura y + 1)
        v_tl = rl.Vector3(x, y + 1.0, z + 1.0)       # Top Left
        v_tr = rl.Vector3(x + 1.0, y + 1.0, z + 1.0) # Top Right
        # Chão de trás (z + 1, altura y) para fechar o triângulo lateral
        v_bl_back = rl.Vector3(x, y, z + 1.0)
        v_br_back = rl.Vector3(x + 1.0, y, z + 1.0)

        # Face Inclinada (2 triângulos)
        rl.draw_triangle_3d(v_bl, v_br, v_tl, self.wall_color)
        rl.draw_triangle_3d(v_br, v_tr, v_tl, self.wall_color)
        
        # Lateral Esquerda (1 triângulo)
        rl.draw_triangle_3d(v_bl, v_tl, v_bl_back, rl.DARKBLUE)
        
        # Lateral Direita (1 triângulo)
        rl.draw_triangle_3d(v_br, v_br_back, v_tr, rl.DARKBLUE)

    def draw(self):
        #Renderiza a geometria gerada, por enquanto está interado em posição
        for b_type, center_pos, base_pos in self.blocks:
            if b_type == 1:
                rl.draw_cube_v(center_pos, rl.Vector3(1.0, 1.0, 1.0), self.wall_color)
                rl.draw_cube_wires_v(center_pos, rl.Vector3(1.0, 1.0, 1.0), rl.BLACK)
            
            elif b_type == 2:
                self.draw_ramp(base_pos)
                
            elif b_type == 3:
                # Cilindro Low-Poly (8 faces/slices)
                rl.draw_cylinder_ex(
                    rl.Vector3(center_pos.x, center_pos.y - 0.5, center_pos.z), # Base
                    rl.Vector3(center_pos.x, center_pos.y + 0.5, center_pos.z), # Topo
                    0.5, 0.5, 8, self.wall_color
                )
                rl.draw_cylinder_wires_ex(
                    rl.Vector3(center_pos.x, center_pos.y - 0.5, center_pos.z),
                    rl.Vector3(center_pos.x, center_pos.y + 0.5, center_pos.z),
                    0.5, 0.5, 8, rl.BLACK
                )
