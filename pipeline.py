"""Pipeline de detecção de movimento, o MESMO arquivo no Edge e na Cloud."""
import cv2

# Resolução (paisagem), qualidade JPEG (só Cloud) e área mínima proporcional à resolução
CENARIOS = {
    # 640x360 preserva a proporção 16:9 da fonte 1920x1080.
    # 225 mantém a mesma área mínima proporcional do protocolo original.
    1: {"tamanho": (640, 360),   "jpeg": 70, "area_min": 225},
    2: {"tamanho": (1280, 720),  "jpeg": 85, "area_min": 900},
    3: {"tamanho": (1920, 1080), "jpeg": 92, "area_min": 2025},
}


class Detector:
    """Guarda o estado entre quadros. Use um Detector novo a cada execução."""

    def __init__(self, cenario, limiar=25):
        self.cenario = cenario
        self.limiar = limiar
        self.area_min = CENARIOS[cenario]["area_min"]
        self.anterior = None
        self.quadros = 0
        if cenario > 1:
            self.fundo = cv2.createBackgroundSubtractorMOG2(
                history=300, varThreshold=16, detectShadows=True)
            lado = 5 if cenario == 2 else 7
            self.kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (lado, lado))
            self.clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

    def processar(self, quadro):
        """Devolve (movimento_detectado, caixas [x, y, w, h])."""
        cinza = cv2.cvtColor(quadro, cv2.COLOR_BGR2GRAY)
        if self.cenario == 3:  # filtros adicionais de carga pesada
            cinza = cv2.bilateralFilter(cinza, 9, 75, 75)
            cinza = self.clahe.apply(cinza)
        cinza = cv2.GaussianBlur(cinza, (21, 21), 0)
        primeiro = self.quadros == 0
        self.quadros += 1

        if self.cenario == 1:
            anterior, self.anterior = self.anterior, cinza
            if anterior is None:
                return False, []
            diferenca = cv2.absdiff(anterior, cinza)
            _, mascara = cv2.threshold(diferenca, self.limiar, 255, cv2.THRESH_BINARY)
            mascara = cv2.dilate(mascara, None, iterations=2)
        else:
            mascara = self.fundo.apply(cinza)
            if primeiro:  # o MOG2 ainda não tem modelo de fundo
                return False, []
            _, mascara = cv2.threshold(mascara, 200, 255, cv2.THRESH_BINARY)  # remove sombras
            vezes = 1 if self.cenario == 2 else 2
            mascara = cv2.morphologyEx(mascara, cv2.MORPH_OPEN, self.kernel, iterations=vezes)
            mascara = cv2.morphologyEx(mascara, cv2.MORPH_CLOSE, self.kernel, iterations=vezes)
            mascara = cv2.dilate(mascara, self.kernel, iterations=vezes)

        if self.cenario == 3:  # extração detalhada de contornos
            contornos, _ = cv2.findContours(mascara, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        else:
            contornos, _ = cv2.findContours(mascara, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        caixas = []
        for contorno in contornos:
            if cv2.contourArea(contorno) < self.area_min:
                continue
            if self.cenario == 3:
                contorno = cv2.approxPolyDP(cv2.convexHull(contorno), 2, True)
            caixas.append([int(v) for v in cv2.boundingRect(contorno)])
        return bool(caixas), caixas
