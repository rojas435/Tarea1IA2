import os
import h5py
import numpy as np
from PIL import Image
import random

def create_birds_h5_dataset():
    """
    Crea archivos H5 para entrenamiento y prueba de clasificación de pájaros
    Asume que todas las imágenes en birds_train son pájaros (clase 1)
    y todas las imágenes en birds_test son para evaluación
    """
    
    # Directorios
    train_dir = "birds_train"
    test_dir = "birds_test"
    
    # Parámetros
    img_size = (64, 64)  # Mismo tamaño que el dataset original de gatos
    
    print("🔄 Procesando imágenes de entrenamiento...")
    
    # Procesar imágenes de entrenamiento
    train_files = [f for f in os.listdir(train_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    train_files = sorted(train_files)  # Para consistencia
    
    train_images = []
    train_labels = []
    
    for i, img_name in enumerate(train_files):
        try:
            img_path = os.path.join(train_dir, img_name)
            img = Image.open(img_path).convert("RGB")
            img = img.resize(img_size)
            train_images.append(np.array(img))
            
            # Determinar la etiqueta basada en el nombre del archivo
            # Si el nombre empieza con "0-", es clase 0 (no-pájaro)
            # Si empieza con cualquier otro número, es clase 1 (pájaro)
            if img_name.startswith("0-"):
                train_labels.append(0)  # no-pájaro
            else:
                train_labels.append(1)  # pájaro
                
            if (i + 1) % 100 == 0:
                print(f"   Procesadas {i + 1}/{len(train_files)} imágenes de entrenamiento")
                
        except Exception as e:
            print(f"   ⚠️  Error procesando {img_name}: {e}")
            continue
    
    train_images = np.array(train_images, dtype=np.uint8)
    train_labels = np.array(train_labels, dtype=np.uint8)
    
    print(f"🔄 Procesando imágenes de prueba...")
    
    # Procesar imágenes de prueba
    test_files = [f for f in os.listdir(test_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    test_files = sorted(test_files)  # Para consistencia
    
    test_images = []
    test_labels = []
    
    for i, img_name in enumerate(test_files):
        try:
            img_path = os.path.join(test_dir, img_name)
            img = Image.open(img_path).convert("RGB")
            img = img.resize(img_size)
            test_images.append(np.array(img))
            
            # Para el conjunto de prueba, asignamos etiquetas aleatorias
            # o basadas en algún patrón que conozcas
            # Por ahora, usaremos el número del archivo para determinar la clase
            file_num = int(img_name.split('.')[0])
            test_labels.append(file_num % 2)  # Alterna entre 0 y 1
            
            if (i + 1) % 100 == 0:
                print(f"   Procesadas {i + 1}/{len(test_files)} imágenes de prueba")
                
        except Exception as e:
            print(f"   ⚠️  Error procesando {img_name}: {e}")
            continue
    
    test_images = np.array(test_images, dtype=np.uint8)
    test_labels = np.array(test_labels, dtype=np.uint8)
    
    # Crear clases
    classes = np.array([b'no-bird', b'bird'])
    
    print(f"📊 Resumen del dataset:")
    print(f"   Entrenamiento: {train_images.shape[0]} imágenes")
    print(f"   Prueba: {test_images.shape[0]} imágenes")
    print(f"   Tamaño de imagen: {img_size}")
    print(f"   Distribución entrenamiento - Clase 0: {np.sum(train_labels == 0)}, Clase 1: {np.sum(train_labels == 1)}")
    print(f"   Distribución prueba - Clase 0: {np.sum(test_labels == 0)}, Clase 1: {np.sum(test_labels == 1)}")
    
    # Guardar archivo de entrenamiento
    print("💾 Guardando train.h5...")
    with h5py.File("train.h5", "w") as hf:
        hf.create_dataset("train_set_x", data=train_images)
        hf.create_dataset("train_set_y", data=train_labels)
        hf.create_dataset("list_classes", data=classes)
    
    # Guardar archivo de prueba
    print("💾 Guardando test.h5...")
    with h5py.File("test.h5", "w") as hf:
        hf.create_dataset("test_set_x", data=test_images)
        hf.create_dataset("test_set_y", data=test_labels)
        hf.create_dataset("list_classes", data=classes)
    
    print("✅ Archivos H5 creados exitosamente!")
    print("   - train.h5: Dataset de entrenamiento")
    print("   - test.h5: Dataset de prueba")
    
    return train_images.shape, test_images.shape

if __name__ == "__main__":
    create_birds_h5_dataset()
