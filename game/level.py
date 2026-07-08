import numpy as np
import math

class Level:
    def __init__(self):
        # Mapa em formato matricial.
        # 0 = Espaço vazio / Chão
        # 1 = Parede
        # 2 = Rampa (sobe +z)
        # 3 = Cilindro
        # 9 = Spawn
        # (O tipo np.int8 é usado para poupar memória na RAM/GPU)
        self.grid = np.array([
            [
                [1, 1, 1, 1, 1, 1, 1, 1, 1],
                [1, 0, 0, 0, 0, 3, 0, 0, 1],
                [1, 9, 0, 0, 0, 3, 0, 0, 1], # 9 = Spawn, 3 = Cilindro
                [1, 0, 1, 2, 0, 0, 0, 0, 1],
                [1, 0, 0, 1, 2, 0, 0, 0, 1], # 2 = Rampa (Sobe na direção +Z)
                [1, 0, 0, 1, 1, 2, 0, 0, 1],
                [1, 0, 0, 1, 0, 1, 0, 0, 1],
                [1, 0, 0, 1, 0, 0, 0, 0, 1],
                [1, 0, 0, 1, 0, 0, 0, 0, 1],
                [1, 0, 0, 1, 0, 0, 0, 0, 1],
                [1, 1, 1, 1, 1, 1, 1, 1, 1]
            ],
            # ANDAR 1 (Piso Superior)
            [
                [1, 1, 1, 1, 1, 1, 1, 1, 1],
                [1, 1, 1, 1, 1, 1, 1, 1, 1],
                [1, 1, 0, 0, 0, 0, 0, 1, 1],
                [1, 0, 0, 0, 0, 0, 0, 0, 3],
                [1, 0, 0, 0, 0, 0, 0, 0, 3],
                [1, 1, 1, 0, 0, 0, 0, 0, 3],
                [1, 0, 0, 0, 0, 0, 0, 0, 3],
                [1, 0, 0, 0, 0, 0, 0, 0, 3],
                [1, 0, 0, 0, 0, 0, 0, 0, 3],
                [1, 0, 0, 0, 0, 0, 0, 0, 3],
                [1, 1, 1, 1, 1, 1, 1, 1, 1]
            ]
        ], dtype=np.int8)

    def get_spawn_position(self):
        # Encontrar as coordenadas de spawn do jogador (x,z)
        coords = np.argwhere(self.grid == 9)
        if len(coords) > 0:
            y, z, x = coords [0]
            return float(x), float(y), float(z)
        return 1.0, 0.0, 1.0 #backup caso não exista o 9

    def get_floor_height(self, x, z):
        padding = 0.2 
        #Calcula a latura do chão na coordenada exata, subir rampas
        grid_x = int(math.floor(x+0.5))
        grid_z = int(math.floor(z+0.5))

        #GuardRails de limites
        if grid_z < 0 or grid_z >= self.grid.shape[1] or grid_x < 0 or grid_x >= self.grid.shape[2]:
            return 0.0

        #Verifica os andares para encontrar o chão mais alto
        for y in range(self.grid.shape[0] - 1, -1, -1):
            block = self.grid[y, grid_z, grid_x]
            
            if block == 1 or block == 3: # Cubo ou Cilindro
                return float(y + 1)
            elif block == 2: # Rampa
                # A rampa sobe de Z (início) para Z+1 (fim)
                frac_z = z - grid_z + 0.5
                frac_z = max (0.0, min(1.0, frac_z))
                return float(y) + frac_z
        return 0.0 #Chão base

    def is_walkable(self, x, y, z):
        #Define se é ou não "passavel"
        padding = 0.2 #"raio" do jogador para n encostar na parede

        #Testa os 4 pontos do jagador 
        points = [
            (x + padding, z), #frente
            (x - padding, z), #trás
            (x, z + padding), #esquerda
            (x, z - padding)  #direita
        ]

        #Altura do jogador, espaço ocupado no Y entre os pés e a cabeça
        current_head_y = y + 0.8

        #Verifica paredes no eixo (x, z)
        for px, pz in points:
            grid_x = int(math.floor(px+0.5))
            grid_z = int(math.floor(pz+0.5))
            
            if grid_z < 0 or grid_z >= self.grid.shape[1] or grid_x < 0 or grid_x >= self.grid.shape[2]:
                return False

        # Verifica se há blocos sólidos na altura da cabeça/corpo do jogador
            for test_y in range(self.grid.shape[0]):
                block = self.grid[test_y, grid_z, grid_x]
                if block in [1, 3]: # Paredes e Cilindros bloqueiam
                    # Se o bloco está na mesma altura que o corpo do jogador
                    if float(test_y) < current_head_y and float(test_y + 1) > y + 0.3:
                        return False

        return True # Se não bateu em nada, pode avançar