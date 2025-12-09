import os
import random

from core import AmiyaBot, Chain, Message, PluginInstance, GitAutomation
from amiyabot.log import LoggerManager

logger = LoggerManager('chinowords')
plugin_dir = os.path.dirname(__file__)
path = "resource/plugins/chinowords"
words_dir = os.path.join(path)
repo = 'https://github.com/2436238575/chinowords.git'

GitAutomation(path, repo).update(['--depth 1'])

bot = PluginInstance(
    name='兔妈语录',
    version='0.0.1',
    plugin_id='amiyabot-chinowords',
    description='兔妈语录',
    document=f'{plugin_dir}/README.md'
)

@bot.on_message(keywords=['随机兔妈语录', '兔妈语录', '随机语录'])
async def _(data: Message):
    image_files = [f for f in os.listdir(words_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp'))]
    selected_image = random.choice(image_files)
    image_path = os.path.join(words_dir, selected_image)

    return Chain(data, at=False).image(image_path)
