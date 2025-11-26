import os, json
import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.preprocessing.image import ImageDataGenerator

BASE = "classification"
IMG_SIZE = (224,224)
BATCH = 16
EPOCHS = 30
OUT_DIR = "../models/classifier"
os.makedirs(OUT_DIR, exist_ok=True)

train_gen = ImageDataGenerator(rescale=1./255,
                               rotation_range=20,
                               width_shift_range=0.1,
                               height_shift_range=0.1,
                               zoom_range=0.1,
                               horizontal_flip=True).flow_from_directory(
    os.path.join(BASE, "train"), target_size=IMG_SIZE, batch_size=BATCH, class_mode='categorical'
)

val_gen = ImageDataGenerator(rescale=1./255).flow_from_directory(
    os.path.join(BASE, "valid"), target_size=IMG_SIZE, batch_size=BATCH, class_mode='categorical'
)

base = tf.keras.applications.MobileNetV2(input_shape=(*IMG_SIZE,3), include_top=False, weights='imagenet')
base.trainable = False

x = layers.GlobalAveragePooling2D()(base.output)
x = layers.Dense(128, activation='relu')(x)
x = layers.Dropout(0.5)(x)
outputs = layers.Dense(train_gen.num_classes, activation='softmax')(x)

model = models.Model(inputs=base.input, outputs=outputs)
model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])

callbacks = [
    tf.keras.callbacks.ModelCheckpoint(os.path.join(OUT_DIR,'best_classifier.h5'),
                                       monitor='val_accuracy', save_best_only=True),
    tf.keras.callbacks.EarlyStopping(monitor='val_loss', patience=6, restore_best_weights=True)
]

model.fit(train_gen, validation_data=val_gen, epochs=EPOCHS, callbacks=callbacks)

# Guardar mapping labels -> index
with open(os.path.join(OUT_DIR,'labels.json'), 'w', encoding='utf-8') as f:
    json.dump(train_gen.class_indices, f, ensure_ascii=False, indent=2)

print("Modelo guardado en:", OUT_DIR)


