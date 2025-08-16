import os                           # for working with folders and file paths.
import cv2                          #OpenCV library for computer vision tasks.
import numpy as np                  #efficient handling of arrays.

def train_model():
    recognizer = cv2.face.LBPHFaceRecognizer_create()               #Creates an LBPH Face Recognizer object.It learns to recognize the unique patterns in each face.
    path = 'TrainingImage'          #Sets the folder path where your captured face images are stored.This is where the images saved by take_images.py live.
    faces = []                      #to hold grayscale images.
    ids = []                        #to hold corresponding student IDs.

    for dir_name in os.listdir(path):                   #Loops over every entry inside TrainingImage.
        folder_path = os.path.join(path, dir_name)      #Builds the full folder path for this student.
        if not os.path.isdir(folder_path):              #We skip anything that isn’t a folder (e.g., hidden files).
            continue
        
        #Splits the folder name by _ and takes the first part as the ID string.
        #'101_John' → ['101', 'John']
        #id_str = '101'
        id_str = dir_name.split('_')[0]
        try:                            #Converts the ID string into an integer.
            id = int(id_str)            #The recognizer requires IDs as integers.  
        except:
            continue

        for img_file in os.listdir(folder_path):                        #Loops over each image file in this student’s folder.
            img_path = os.path.join(folder_path, img_file)              #Builds the full path to the image.
            img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)            #Reads the image in grayscale.
            if img is None:                                             #Some files might be corrupt or not images—skip them.
                continue
            faces.append(img)                                           #Stores the face image and the student’s ID in their respective lists.
            ids.append(id)

    recognizer.train(faces, np.array(ids))                             #Trains the recognizer: I)faces:list of images.  II)np.array(ids):array of IDs.
    os.makedirs("TrainingImageLabel", exist_ok=True)                   #Creates a directory TrainingImageLabel if it doesn’t already exist.This is where you’ll save the trained model file (Trainer.yml).
    recognizer.save("TrainingImageLabel/Trainer.yml")                  #Saves the trained recognizer model to a .yml file.Later, recognize.py will load this file to do face recognition.
    print("Model Trained Successfully")
    







# |    | Step                   | What Happens                                       |
# | -- | ---------------------- | -------------------------------------------------- |
# | 1  | Import modules         | Loads `os`, `cv2`, and `numpy` libraries           |
# | 2  | Create recognizer      | Initializes the LBPH face recognizer object        |
# | 3  | Set training path      | Defines `TrainingImage` folder as source of images |
# | 4  | Initialize lists       | Prepares empty lists for faces and IDs             |
# | 5  | Loop through folders   | For each student folder inside `TrainingImage`     |
# | 6  | Extract ID             | Splits folder name to get numeric ID               |
# | 7  | Loop through images    | For each image in the student’s folder             |
# | 8  | Load grayscale image   | Reads image as grayscale                           |
# | 9  | Skip invalid images    | Continues if image failed to load                  |
# | 10 | Append data            | Adds image and ID to training lists                |
# | 11 | Train recognizer       | Trains the recognizer with all faces and IDs       |
# | 12 | Create model directory | Makes `TrainingImageLabel` folder if not exists    |
# | 13 | Save trained model     | Writes `Trainer.yml` containing the trained model  |
# | 14 | Print success message  | Displays confirmation that training is complete    |
