import os
import random

from core import Chain, Message, PluginInstance, GitAutomation
from core.database.bot import Admin
from amiyabot.log import LoggerManager

logger = LoggerManager('chinowords')
plugin_dir = os.path.dirname(__file__)
path = "resource/plugins/chinowords"
words_dir = os.path.join(path)
repo = 'https://github.com/2436238575/chinowords.git'


def update_repo():
    """更新仓库"""
    try:
        GitAutomation(path, repo).update(['--depth', '1'])
        logger.info('语录仓库更新成功')
        return True
    except Exception as e:
        logger.error(f'语录仓库更新失败: {e}')
        return False


def get_image_files():
    """获取所有图片文件"""
    if not os.path.exists(words_dir):
        return []
    return [f for f in os.listdir(words_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp'))]


# 初始化时更新仓库
update_repo()

bot = PluginInstance(
    name='兔妈语录',
    version='0.1.0',
    plugin_id='amiyabot-chinowords',
    plugin_type='',
    description='兔妈语录',
    document=f'{plugin_dir}/README.md'
)


@bot.on_message(keywords=['随机兔妈语录', '兔妈语录', '随机语录'])
async def random_words(data: Message):
    """随机发送一张语录图片"""
    image_files = get_image_files()

    if not image_files:
        logger.warning('语录图库为空')
        return Chain(data, reference=True).text('语录图库为空 请先更新语录')

    selected_image = random.choice(image_files)
    image_path = os.path.join(words_dir, selected_image)

    logger.info(f'发送语录: {selected_image}')
    return Chain(data, at=False).image(image_path)


@bot.on_message(keywords=['更新兔妈语录', '更新语录'])
async def update_words(data: Message):
    if not bool(Admin.get_or_none(account=data.user_id)):
        return None
    """手动更新语录仓库"""
    await data.send(Chain(data).text('正在更新语录 请稍候...'))

    old_count = len(get_image_files())
    success = update_repo()
    new_count = len(get_image_files())

    if success:
        diff = new_count - old_count
        if diff > 0:
            msg = f'语录更新成功\n新增 {diff} 条语录 当前共 {new_count} 条'
        elif diff < 0:
            msg = f'语录更新成功\n减少 {abs(diff)} 条语录 当前共 {new_count} 条'
        else:
            msg = f'语录已是最新\n当前共 {new_count} 条'
        return Chain(data, reference=True).text(msg)
    else:
        return Chain(data, reference=True).text('语录更新失败 请查看日志')


@bot.on_message(keywords=['语录数量', '兔妈语录数量'])
async def words_count(data: Message):
    """查询语录数量"""
    count = len(get_image_files())
    return Chain(data, reference=True).text(f'当前语录库共有 {count} 条语录')
