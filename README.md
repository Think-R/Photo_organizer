# Photo Organizer

## The problem
In my first calculus lecture I had no notebook or other device, so I took a photo of the board each time the professor wrote something new. I thought it was a good and practical way to take notes. By the end of the session my gallery held more than 20 photos, and I could not tell which one covered which part of the lesson. Finding a single topic meant opening the photos one by one and checking their content, which made me avoid going back to my notes.

## What it does
The tool reads every image in a folder, asks Claude to name the topic shown in each photo, and sorts the photos into folders named after those topics. If a photo matches a topic that already has a folder, it goes into that folder. Otherwise, a new folder is created. Later, finding the notes on one topic means opening one folder instead of scrolling through the gallery.

Supported formats: JPG, JPEG, PNG, GIF and WEBP. HEIC photos must be converted first.

## Setup
1. Install Python 3.
2. Run `pip3 install -r requirements.txt`.
3. Get an Anthropic API key and set it as the `ANTHROPIC_API_KEY` environment variable. Each photo is one paid API call.
4. The first run downloads a local embedding model, so it needs an internet connection once.

## How to run
Run `python3 organize.py` from the folder that contains the photos.

**Warning:** this version MOVES every supported image in that folder into topic folders, and every existing subfolder is treated as a topic. Run it only on a copy of your photos or in a test folder.

To print the similarity score for every comparison (useful when tuning the threshold), set `DEBUG = True` near the top of `organize.py`.

## How it works
1. Existing subfolders are loaded as known topics.
2. Each image is sent to Claude, which returns a short title (2-5 words).
3. The title is converted into a vector locally, using the all-MiniLM-L6-v2 model from the sentence-transformers library.
4. The vector is compared with the vectors of all known topics using cosine similarity. If the best score is above 0.7, the photo joins that topic's folder. Otherwise, a new folder is created with the title as its name.
5. If a photo matches an existing topic and a file with the same name is already in that folder, the move is skipped and a message is printed. A photo that starts a new topic is moved without this check.

## Design decisions
**Local embeddings.** I run the embedding model on my own computer because it is free, needs no second account or API key, and works offline after the first download.

**Comparing titles, not images.** The title Claude gives is not always worded the same way (the same photo was once called "Function Transformations and Reflections" and another time "Transformations of Functions"). Turning the title into a vector makes these different wordings land close together. The weakness of this design is that the result depends on Claude's title for each photo. Comparing image vectors directly would remove that dependency, but I have not tested it. I expect image vectors to capture how a photo looks (handwriting, board, angle) more than what it says, so my plan is to test them as a second signal, not a replacement.

**Threshold of 0.7.** This is a starting value, tuned on a small number of examples: a photo of the same topic scored 0.84 and matched, and a related but different topic scored 0.64 and did not. It has not been validated on a larger set, and I plan to tune it using hand-labeled photos.

## Known limitations
- **Photos are moved, not copied.** A wrong label leaves a photo in the wrong folder, with no original left in place. A copy mode is planned.
- **Every subfolder is treated as a topic**, including hidden ones such as `.git`.
- **HEIC photos are not supported**, and iPhone photos are often HEIC. They must be converted manually first.
- **The duplicate check compares file names, not content, and only runs when a photo matches an existing topic.** In that case a second photo with the same name is skipped. A same-name file in a brand-new topic folder would be overwritten without a warning (unlikely, because a repeated title would match the existing folder), and two identical photos with different names are not detected.
- **No retry on network errors.** A timeout stops the whole run.
- **Re-running re-labels everything left in the folder**, and each photo is a new paid API call.
- **Photos are sent in full size** to the API, which is slow and costs more. Resizing is planned.
- **Accuracy has not been measured**, and the tool has only been tested on lecture photos. Other kinds of photos have not been tried.
- **Titles can vary between runs**, which can create near-duplicate folders.
- **Privacy:** every photo is sent to a third-party API (Anthropic). Do not use it on photos you would not want to upload.
- **There is no interface and no tests yet.** It is a command-line script.

## Status
This project is work in progress. I am working through the limitations above and expect to find more as I test, and I will add them to the list. The next steps are copying photos instead of moving them, retrying after network errors, and automatic HEIC conversion. After that, I plan to measure accuracy on hand-labeled photos.

## License
MIT. See the `LICENSE` file.
