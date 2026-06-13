import cv2

print("Procurando câmeras disponíveis...")

backends = [
    (cv2.CAP_DSHOW, "DirectShow"),
    (cv2.CAP_MSMF,  "Microsoft Media Foundation"),
    (cv2.CAP_ANY,   "Auto"),
]

encontradas = []

for idx in range(4):
    for backend, nome_backend in backends:
        cap = cv2.VideoCapture(idx, backend)
        if cap.isOpened():
            ok, frame = cap.read()
            if ok and frame is not None:
                print(f"  ✅ Câmera encontrada: índice={idx}, backend={nome_backend}, resolução={frame.shape[1]}x{frame.shape[0]}")
                encontradas.append((idx, backend, nome_backend))
            cap.release()

if not encontradas:
    print("  ❌ Nenhuma câmera encontrada. Verifique se a webcam está conectada e os drivers instalados.")
else:
    idx, backend, nome = encontradas[0]
    print(f"\nMelhor opção: índice={idx}, backend={nome}")
