import pyray as rl

class PlayerCamera:
    def __init__(self, start_x, start_y, start_z):
        # Definir 3 vetores para construir a matriz view (LookAt)
        self.cam = rl.Camera3D()
        self.eye_level = 0.5 #Altura dos olhos do jogador

        #Position - (X, Y, Z) - Onde a camera está no espaço 3D
        self.cam.position = rl.Vector3(start_x, 0.5, start_z)

        #Target - Para onde a camera aponta
        self.cam.target = rl.Vector3(start_x, 0.5, start_z+1.0)

        #UP - onde é cima 
        self.cam.up = rl.Vector3(0.0, 1.0, 0.0)

        #Projection - Matriz - Fov
        self.cam.fovy = 60.0
        self.cam.projection = rl.CAMERA_PERSPECTIVE

        #Variáveis da gravidade
        self.y_velocity = 0.0
        self.gravity = 15.0 #Força de aceleração da gravidade

    def update(self, level):
        #Captura o tempo do quadro atual para tornar a gravidade independente do FPS
        dt = rl.get_frame_time()
        if dt > 0.1: 
            dt = 0.1  # Proteção contra travamentos abruptos do sistema


        # 1 Guarda a posição antes de se mover
        old_x = self.cam.position.x
        old_z = self.cam.position.z

        #O y atual (pés) é a posição da câmera menos o eye_level
        current_y = self.cam.position.y - self.eye_level

        # 2 Input do jogador
        rl.update_camera(self.cam, rl.CAMERA_FIRST_PERSON)
        
        # Calcula o deslocamento da camera
        diff_x = self.cam.position.x - old_x
        diff_z = self.cam.position.z - old_z

        # 3 Colisões X Y Z
        # Colisão X
        if not level.is_walkable(self.cam.position.x, current_y, old_z):
            self.cam.position.x = old_x
            self.cam.target.x -= diff_x 

        # Colisão Z
        if not level.is_walkable(self.cam.position.x, current_y, self.cam.position.z):
            self.cam.position.z = old_z
            self.cam.target.z -= diff_z

        # Ajuste de Altura (Gravidade / Subir Rampas)
        target_floor_y = level.get_floor_height(self.cam.position.x, self.cam.position.z)
        
        # --- MOTOR DE FÍSICA DE GRAVIDADE ---
        if current_y > target_floor_y:
            # Se o jogador estiver acima do chão (caindo), aplica aceleração constante
            self.y_velocity -= self.gravity * dt
            current_y += self.y_velocity * dt
            
            # Detecção de impacto com o chão durante a queda
            if current_y <= target_floor_y:
                current_y = target_floor_y
                self.y_velocity = 0.0
        else:
            # Se estiver subindo uma rampa ou degrau, acompanha o terreno diretamente
            current_y = target_floor_y
            self.y_velocity = 0.0

        # Suavização simples para subir e descer (Interpolação Linear)
        new_camera_y = current_y + self.eye_level
        
        # Ajusta a câMEra e o target para manterem o eixo visual correto
        y_diff = new_camera_y - self.cam.position.y
        
        self.cam.position.y = new_camera_y
        self.cam.target.y += y_diff

    def get_position(self):
        return self.cam.position