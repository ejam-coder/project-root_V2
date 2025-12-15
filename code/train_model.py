import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense
from tensorflow.keras.utils import to_categorical
import os
import pickle

# --- Configuración de rutas ---
# Carga de CSV para P1 y P2
DATA_PATHS = ['../data/landmarks_csv/player_1', '../data/landmarks_csv/player_2'] 
MODEL_FILENAME = '../models/pose_classifier_mlp.h5'
LABEL_FILENAME = '../models/label_encoder.pkl'

# project-root/code/train_model.py (FINAL CON LIMPIEZA ROBUSTA)

# ... (Imports anteriores) ...

# ... (Variables DATA_PATHS, MODEL_FILENAME, etc., anteriores) ...

def load_data(paths):
    all_data = []
    
    for path in paths:
        for filename in os.listdir(path):
            if filename.endswith(".csv"):
                filepath = os.path.join(path, filename)
                # Cargamos sin header (header=None)
                df = pd.read_csv(filepath, header=None)
                all_data.append(df)
            
    if not all_data:
        print("Error: No se encontraron archivos CSV. ¡Revisa la ruta!")
        return None, None, None
        
    data = pd.concat(all_data, ignore_index=True)

    # === BLOQUE DE LIMPIEZA Y VALIDACIÓN CRÍTICO ===
    
    # 1. Identificar la última columna (etiqueta)
    label_col = data.columns[-1]
    
    # 2. Convertir TODAS las demás columnas (features) a números. 
    # Los valores que no son números (el error 'object') se convierten a NaN.
    X_cols = data.columns[:-1]
    for col in X_cols:
        data[col] = pd.to_numeric(data[col], errors='coerce')
    
    # 3. Eliminar todas las filas que contengan cualquier NaN 
    # (ya sea por error de grabación o por un valor perdido).
    data = data.dropna()
    
    # 4. Validar la consistencia de la dimensión
    X_clean = data.iloc[:, :-1].values
    y_raw = data.iloc[:, -1].values

    if X_clean.shape[1] != 51:
        print(f"ERROR: La dimensión de los features cargados es {X_clean.shape[1]}, pero se esperaban 51 (17 * 3).")
        print("Esto significa que el script de grabación de 51 features NO SOBRESCRIBIÓ los archivos CSV antiguos de 99 features.")
        return None, None, None
    # ===============================================

    # 5. Codificar etiquetas 
    le = LabelEncoder()
    y_encoded = le.fit_transform(y_raw)
    y = to_categorical(y_encoded) 

    return X_clean, y, le

if __name__ == "__main__":
    X, y, label_encoder = load_data(DATA_PATHS)

    if X is not None:
        # Verificar que la dimensión es 51 (17 keypoints * 3)
        print(f"Dimensión de Features de entrada (X.shape[1]): {X.shape[1]}")
        if X.shape[1] != 51:
            print("ERROR: La dimensión no es 51. Revisa tu script de grabación.")
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
        
        # 5. Crear el modelo MLP (la capa de entrada se ajusta a 51)
        model = Sequential()
        model.add(Dense(128, activation='relu', input_shape=(X_train.shape[1],)))
        model.add(Dense(64, activation='relu'))
        model.add(Dense(y.shape[1], activation='softmax')) 

        model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
        
        print("\nEntrenando el modelo...")
        history = model.fit(
            X_train, y_train, epochs=50, batch_size=32, validation_data=(X_test, y_test), verbose=1
        )

        # 6. Guardar Modelo y Encoder
        os.makedirs('../models', exist_ok=True)
        model.save(MODEL_FILENAME)
        with open(LABEL_FILENAME, 'wb') as file:
            pickle.dump(label_encoder, file)

        loss, acc = model.evaluate(X_test, y_test, verbose=0)
        print(f"\nPrecisión final en datos de prueba: {acc*100:.2f}%")