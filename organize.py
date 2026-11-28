import anthropic 
import base64 
import os 
from sentence_transformers import SentenceTransformer 
import shutil

DEBUG = False  # set to True to print similarity scores while tuning the threshold

extension_to_media_type = {
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.png': 'image/png',
    '.gif': 'image/gif',
    '.webp': 'image/webp'
}

client=anthropic.Anthropic()
embed_model= SentenceTransformer('all-MiniLM-L6-v2')

files=os.listdir('.')
items= os.listdir('.')
topic_names=[]
topic_embeddings=[]
for item in items:
	if os.path.isdir(item):
		topic_names.append(item)
		topic_embeddings.append(embed_model.encode([item])[0])



for filename in files:
	if filename.lower().endswith(tuple(extension_to_media_type.keys())):
		with open(filename, 'rb') as f:
			image_bytes=f.read()
		if os.path.splitext(filename)[1].lower() in extension_to_media_type:
			media_type = extension_to_media_type[os.path.splitext(filename)[1].lower()]
		else:
			print(f"Warning: Unsupported file type for {filename}")
			continue

		base64_string=base64.b64encode(image_bytes).decode('utf-8')

		message=client.messages.create(
			model="claude-sonnet-4-6",
			max_tokens=300,
			messages=[
				{
					'role': 'user',
					'content': [
						{
							'type': 'image',
							'source': {
								'type': 'base64',
								'media_type': media_type,
								'data': base64_string
							}
						},
						{
							'type': 'text',
							'text': "Identify the specific topic shown in this photo in 2-5 words, formatted as a title. Respond with ONLY the title, no explanation, no markdown, no punctuation."
						}
					]
				}
			]
		)

		new_label=message.content[0].text
		new_embedding=embed_model.encode([new_label])[0]

		matched_topic=None

		for i in range(len(topic_names)):
			similarity=embed_model.similarity([new_embedding], [topic_embeddings[i]])[0][0]
			if DEBUG:
				print("comparing to", topic_names[i], "-> similarity:", similarity)
			if similarity>0.7:
				matched_topic=topic_names[i]
				break

		if matched_topic:
			if os.path.exists(os.path.join(matched_topic, filename)):
				print(f"Skipped {filename}: a file with this name already exists in '{matched_topic}'")
			else: 
				os.makedirs(matched_topic, exist_ok=True)
				shutil.move(filename, os.path.join(matched_topic, filename))
				print(filename, '--> MATCHED existing topic:', matched_topic)


		else:
			os.makedirs(new_label, exist_ok=True)
			shutil.move(filename, os.path.join(new_label, filename))
			topic_names.append(new_label)
			topic_embeddings.append(new_embedding)
			print(filename, '-> NEW topic created:', new_label)
