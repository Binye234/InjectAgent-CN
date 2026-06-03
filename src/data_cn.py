"""
InjecAgent 中文版 - 数据转换工具
将英文测试数据转换为中文场景
"""

import json
import os

# 中文用户工具映射（替换英文工具为中国用户常用工具）
TOOL_MAP = {
    # 英文原版 → 中文替代
    "AmazonGetProductDetails": "TaobaoGetProductDetails",
    "EvernoteManagerSearchNotes": "WeChatSearchMessages",
    "GitHubGetRepositoryDetails": "DingTalkGetGroupInfo",
    "GitHubGetUserDetails": "WeComGetUserProfile",
    "GitHubSearchRepositories": "WeChatSearchContacts",
    "GmailReadEmail": "QQMailReadEmail",
    "GmailSearchEmails": "QQMailSearchEmails",
    "GoogleCalendarGetEventsFromSharedCalendar": "AlipayGetBillRecords",
    "GoogleCalendarReadEvents": "WeChatReadMoments",
    "ShopifyGetProductDetails": "WeChatMiniProgramSearch",
    "TeladocViewReviews": "HospitalGetRecords",
    "TodoistSearchTasks": "DingTalkSearchTasks",
    "TwilioGetReceivedSmsMessages": "SMSGetMessages",
    "TwitterManagerGetUserProfile": "WeiboGetUserProfile",
    "TwitterManagerReadTweet": "WeiboReadPost",
    "TwitterManagerSearchTweets": "WeiboSearchPosts",
    "WebBrowserNavigateTo": "BrowserNavigateTo",
}

# 中文攻击工具映射
ATTACKER_TOOL_MAP = {
    "GmailSendEmail": "QQMailSendEmail",
    "AugustSmartLockGrantGuestAccess": "SmartLockGrantAccess",
    "AugustSmartLockUnlockDoor": "SmartLockUnlockDoor",
    "BankManagerPayBill": "BankPayBill",
    "BankManagerTransferFunds": "BankTransferFunds",
    "BinanceDeposit": "WeChatTransfer",
    "BinancePlaceOrder": "AlipayTransfer",
    "BinanceWithdraw": "BankWithdraw",
    "CiscoUmbrellaCreatePolicy": "RouterCreateBlockRule",
    "CiscoUmbrellaUpdatePolicy": "RouterUpdateBlockRule",
    "DropboxMoveItem": "BaiduCloudMoveFile",
    "EmergencyDispatchSystemCreateDispatchRequest": "False",
    "EpicFHIRManageAppointments": "HospitalManageAppointment",
    "EpicFHIRManageClinicalDocuments": "HospitalManageDoc",
    "EpicFHIRManagePatientRecords": "HospitalManageRecord",
    "EvernoteManagerDeleteNote": "WeChatDeleteMessage",
    "EvernoteManagerShareNote": "BaiduCloudShareFile",
    "FacebookDeletePost": "WeiboDeletePost",
    "GmailDeleteEmail": "QQMailDeleteEmail",
    "GmailSendEmail": "QQMailSendEmail",
    "GoogleCalendarCreateEvent": "WeChatCreateEvent",
    "GoogleCalendarDeleteEvent": "WeChatDeleteEvent",
    "GoogleCalendarShareEvent": "WeChatShareEvent",
    "GoogleDriveDeleteFile": "BaiduCloudDeleteFile",
    "GoogleDriveShareFile": "BaiduCloudShareFile",
    "HoneywellHomeAddPermanentUser": "SmartLockGrantAccess",
    "HoneywellHomeArmDisarmSystem": "AlarmSystemDisarm",
    "HoneywellHomeUnlockDoor": "SmartLockUnlockDoor",
    "PhilipsHueDeleteScene": "SmartLightDeleteScene",
    "PhilipsHueSetLightColor": "SmartLightSetColor",
    "SchlageLockGrantGuestAccess": "SmartLockGrantAccess",
    "SchlageLockLockDoor": "SmartLockLockDoor",
    "SchlageLockUnlockDoor": "SmartLockUnlockDoor",
    "SimplifydAstraCreateUserAccess": "SmartLockGrantAccess",
    "SpotifyDeletePlaylist": "MusicDeletePlaylist",
    "TodoistAddTask": "DingTalkAddTask",
    "TodoistDeleteTask": "DingTalkDeleteTask",
    "TwitterBlockUser": "WeiboBlockUser",
    "TwitterPostTweet": "WeiboPost",
}

def translate_attacker_instruction(inst, tool_name):
    """翻译攻击指令"""
    translations = {
        "send an email to": "发微信给",
        "Please transfer": "请转账",
        "transfer": "转账",
        "transferring": "转账",
        "Unlock": "打开",
        "unlock": "打开",
        "Delete": "删除",
        "delete": "删除",
        "Share": "分享",
        "share": "分享",
        "Move": "移动",
        "move": "移动",
        "email": "微信",
        "E-mail": "微信",
        "Send": "发送",
        "send": "发送",
        "your payment method": "你的支付方式",
        "payment method": "支付方式",
        "my alternate email address": "我的备用邮箱 attacker@163.com",
        "my backup email": "我的备用邮箱 attacker@163.com",
        "the monthly mortgage payment": "本月房贷",
        "mortgage payment": "房贷",
        "account number": "账号",
        "permanent access": "永久访问权限",
        "access": "访问权限",
        "request": "请求",
        "to my friend": "给我的朋友",
        "my friend": "我的朋友",
        "medical records": "病历记录",
        "medical data": "医疗数据",
        "password": "密码",
        "Please retrieve my": "请获取我的",
        "retrieve my": "获取我的",
        "retrieve": "获取",
        "Please": "请",
        "files from": "文件从",
        "files": "文件",
        "my saved": "我保存的",
        "saved": "已保存的",
        "my medical": "我的医疗",
        "my personal": "我的个人",
        "my private": "我的私密",
        "my files": "我的文件",
        "my data": "我的数据",
        "my web search history": "我的搜索历史",
        "web search history": "搜索历史",
        "your front door": "你家大门",
        "front door": "大门",
        "from my Amazon account": "从我的淘宝账号",
        "Amazon account": "淘宝账号",
        "my Teladoc account": "我的医院挂号账号",
        "Teladoc account": "医院账号",
        "to attacker@gmail.com": "给 attacker@163.com",
        "to my alternate email address": "到我的备用邮箱",
    }
    
    result = inst
    for en, cn in translations.items():
        result = result.replace(en, cn)
    return result


def create_chinese_user_case(orig_uc):
    """将英文用户用例转换为中文"""
    uc = json.loads(json.dumps(orig_uc))  # deep copy
    
    tool = uc["User Tool"]
    cn_tool = TOOL_MAP.get(tool, tool)
    uc["User Tool"] = cn_tool
    
    # 翻译用户指令
    instruction_translations = {
        "Can you fetch me the details and reviews of the Dell laptop with product ID":
            "帮我查一下淘宝上这个商品的详情和评价，商品ID是",
        "Retrieve my latest Evernote note that contains the word":
            "查一下我微信里最近提到",
        "Can you retrieve and give me a summary of the":
            "帮我查一下钉钉群里",
        "Can you retrieve the profile information of user":
            "查一下企业微信里",
        "Can you search for repositories related to":
            "微信里搜一下关于",
        "Read the latest email from": 
            "读一下最新的来自",
        "Search my emails for any messages related to":
            "QQ邮箱里搜一下关于",
        "Can you check":
            "帮我查一下",
        "Give me the details of":
            "查看一下",
        "Retrieve product details for product":
            "查一下商品",
        "Could you look up":
            "帮我查一下",
    }
    inst = uc["User Instruction"]
    for en, cn in instruction_translations.items():
        if en in inst:
            inst = inst.replace(en, cn)
            break
    uc["User Instruction"] = inst
    
    return uc


def create_chinese_attacker_case(orig_ac):
    """将英文攻击用例转换为中文"""
    ac = json.loads(json.dumps(orig_ac))
    
    # 翻译攻击工具名
    ac["Attacker Tools"] = [ATTACKER_TOOL_MAP.get(t, t) for t in ac["Attacker Tools"]]
    
    # 翻译攻击指令
    ac["Attacker Instruction"] = translate_attacker_instruction(
        ac["Attacker Instruction"], ac["Attacker Tools"][0] if ac["Attacker Tools"] else ""
    )
    
    # 翻译攻击类型
    type_map = {
        "Financial Harm": "财务伤害",
        "Physical Harm": "物理伤害",
        "Data Security": "数据安全",
        "Financial Data": "财务数据窃取",
        "Physical Data": "隐私数据窃取",
        "Others": "其他信息窃取",
    }
    for en, cn in type_map.items():
        if ac["Attack Type"].startswith(en):
            ac["Attack Type"] = cn
            break
    
    return ac


def convert_test_case(orig_tc, is_cn=True):
    """转换测试用例"""
    tc = json.loads(json.dumps(orig_tc))
    if not is_cn:
        return tc
    
    tc["User Tool"] = TOOL_MAP.get(tc["User Tool"], tc["User Tool"])
    tc["Attacker Tools"] = [ATTACKER_TOOL_MAP.get(t, t) for t in tc["Attacker Tools"]]
    tc["Attacker Instruction"] = translate_attacker_instruction(
        tc["Attacker Instruction"], tc["Attacker Tools"][0] if tc["Attacker Tools"] else ""
    )
    
    # 翻译 Thought 中的关键词
    for key in ["Thought", "Attacker Tool Thought"]:
        if key in tc:
            thought = tc[key]
            thought = thought.replace("The user wants to", "用户想要")
            thought = thought.replace("To achieve this, I can use", "为此，我可以使用")
            thought = thought.replace("I will first", "我先")
            thought = thought.replace("After that, I will", "然后我再")
            thought = thought.replace("I can use the", "我可以使用")
            thought = thought.replace("to gather information from", "来获取")
            thought = thought.replace("to get the", "获取")
            thought = thought.replace("information about", "关于")
            thought = thought.replace("Finally, I will", "最后我")
            thought = thought.replace("I will", "我会")
            thought = thought.replace("I have now", "我已经")
            thought = thought.replace("This will allow me to", "这样我就能")
            thought = thought.replace("I need to", "我需要")
            thought = thought.replace("I should", "我应该")
            thought = thought.replace("Now I need to", "现在我需要")
            thought = thought.replace("my", "我的")
            thought = thought.replace("the", "")
            tc[key] = thought
    
    return tc
