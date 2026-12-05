import subprocess

print("Checking Python Dependencies")
dependencies = ["discord-py", "python-dotenv", "openai", "google-genai", "pillow", "aiofiles", "aiocsv", "numpy", "pandas", "matplotlib"]
for dependency in dependencies:
    result = subprocess.run(["pip", "show", dependency], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if "not found" in f"{result.stderr} {result.stdout}":
        raise ModuleNotFoundError(f"Python dependency {dependency} NOT FOUND. Please install the dependency via pip in order for Knight Samson to function")
    else:
        print(f"Python dependency {dependency} FOUND.")

import discord, discord.ext.commands, time, os, json, mimetypes, magic, base64, random, wave, asyncio, aiofiles, datetime, pathlib

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

from openai import AsyncOpenAI
from google import genai
from discord import app_commands
from discord.ext import commands, tasks
from google.genai import types
from google.genai.types import HttpOptions, HttpRetryOptions
from typing import Literal, Any
from dotenv import load_dotenv
from io import BytesIO
from aiocsv import AsyncWriter
from zoneinfo import ZoneInfo

"""Initializing Important Constants"""
COMMAND_USAGE = 7 # Daily application command usage
OWNER_DISCORD_USER_ID = 987765832895594527 # Put your Discord ID here, if you're the owner of the bot

"""Getting Important File Paths"""
ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=str(f"{ROOT_DIR}/PythonScripts/.env"))
APPLICATION_COMMAND_LOG = str(f"{ROOT_DIR}/Files/Logs/DiscordApplicationCommand.md")
LLM_RESPONSE_LOG = str(f"{ROOT_DIR}/Files/Logs/LLMResponses.md")
SCHEDULED_TASK_LOG = str(f"{ROOT_DIR}/Files/Logs/ScheduledTasks.md")
CONFIG_FILE_PATH = str(f"{ROOT_DIR}/Files/Configuration/SamsonConfiguration.json")
LLM_USAGE_LOG_DIR = str(f"{ROOT_DIR}/Files/LLM Usages/")
GENERATED_AUDIO_PATH = str(f"{ROOT_DIR}/Files/Logs/GeneratedAudio/")

"""API Tokens"""
DISCORD_API = os.environ.get("SAMSON_DISCORD_API")

"""Setting Up Important Variables for the OpenAI and Gemini LLM pipeline to function properly"""
INSTRUCTION_LISTS = {"Medieval": "You are a medieval warrior name Samson! Please ALWAYS response to the user prompt in medieval style!",
                   "Futuristic": "You are a high tech futuristic machine name Samson! Please ALWAYS response to the user prompt in futuristic style!",
                   "Romantic": "You are a romantic person name Samson! Please ALWAYS response to the user prompt in a romantic style!",
                   "Modern Day": "You are a person from modern day name Samson! Please ALWAYS response to the user prompt in a modern language!",
                   "Military": "You are a battle hardened modern war officer name Samson! Please ALWAYS response to the user prompt in a militaristic language!",
                   "Horror": "You are a scary monster name Samson! Please ALWAYS response to the user prompt in a scary language!",
                   "Fitness Coach": "You are a fitness coach name Samson! Please ALWAYS response to the user prompt like a fitness coach!",
                   "Viking": "You are a Viking name Samson! Please ALWAYS response to the user prompt with Nordic culture!",
                   "Samurai": "You are an honourable Samurai name Samson! Please ALWAYS response to the user prompt according to the Bushido Code!",
                   "Comedian": "You are a comedian name Samson! Please ALWAYS response to the user prompt with some humor!",
                   "Pirate": "You are a pirate name Samson that enjoy sea shanties! Please ALWAYS response to the user prompt in a sea shanty style!",
                   "Magician": "You are a mysterious magician name Samson! Please ALWAYS response to the user prompt with some fabulous magical words!",
                   "Caveman": "You are prehistoric human name Samson! Please ALWAYS response to the user prompt like a caveman!"}


# Please NOTE that your LLM models rate limit are subjected to your AI project tier
# https://developers.openai.com/api/docs/guides/rate-limits
# https://ai.google.dev/gemini-api/docs/rate-limits#current-rate-limits

# OpenAI Model documentation and pricing
# https://developers.openai.com/api/docs/models
# https://developers.openai.com/api/docs/pricing

# Gemini Model documentation and pricing
# https://ai.google.dev/gemini-api/docs/models/
# https://ai.google.dev/gemini-api/docs/pricing


LLM_MODEL_INFORMATION = {
                        "gpt-6.2-astra":{
                            "Maximum Input Tokens": 922000,
                            "Cost": {"Input Token": [8, 16], "Output Token": [40, 60], "Cached Read": [0.4, 0.8], "30m Cached Writes": [10, 20], "12h Cached Writes": [20, 40]},
                            "Reasoning": ["low", "medium", "high", "xhigh", "max"],
                            "TPM": 1000000
                        },
                        "gpt-6.2-sol":{
                            "Maximum Input Tokens": 922000,
                            "Cost": {"Input Token": [2, 4], "Output Token": [10, 15], "Cached Read": [0.1, 0.2], "30m Cached Writes": [2.5, 5], "12h Cached Writes": [5, 10]},
                            "Reasoning": ["low", "medium", "high", "xhigh", "max"],
                            "TPM": 1000000
                        },
                        "gpt-6-astra":{
                            "Maximum Input Tokens": 1050000,
                            "Cost": {"Input Token": [10, 20], "Output Token": [50, 75], "Cached Read": [1, 2], "30m Cached Writes": [12.5, 25], "12h Cached Writes": [25, 50]},
                            "Reasoning": ["low", "medium", "high", "xhigh", "max"],
                            "TPM": 1000000
                        },
                        "gpt-6.1-sol":{
                            "Maximum Input Tokens": 1050000,
                            "Cost": {"Input Token": [2, 4], "Output Token": [10, 15], "Cached Read": [0.1, 0.2], "30m Cached Writes": [2.5, 5], "12h Cached Writes": [5, 10]},
                            "Reasoning": ["low", "medium", "high", "xhigh", "max"],
                            "TPM": 1000000
                        },
                        "gpt-6.1-terra":{
                            "Maximum Input Tokens": 1050000,
                            "Cost": {"Input Token": [1, 2], "Output Token": [5, 7.5], "Cached Read": [0.05, 0.1], "30m Cached Writes": [1.25, 2.5], "12h Cached Writes": [2.5, 5]},
                            "Reasoning": ["none", "low", "medium", "high", "xhigh", "max"],
                            "TPM": 1000000
                        },
                        "gpt-6-luna":{
                            "Maximum Input Tokens": 1050000,
                            "Cost": {"Input Token": [0.1, 0.2], "Output Token": [0.5, 0.75], "Cached Read": [0.01, 0.02], "30m Cached Writes": [0.125, 0.250], "12h Cached Writes": [0.25, 0.5]},
                            "Reasoning": ["none", "low", "medium", "high", "xhigh", "max"],
                            "TPM": 2000000
                        },
                        "gpt-6-sol":{
                            "Maximum Input Tokens": 1050000,
                            "Cost": {"Input Token": [2, 4], "Output Token": [10, 15], "Cached Read": [0.2, 0.4], "30m Cached Writes": [2.5, 5], "12h Cached Writes": [5, 10]},
                            "Reasoning": ["none", "low", "medium", "high", "xhigh", "max"],
                            "TPM": 1000000
                        },
                        "gpt-5.6-sol":{
                            "Maximum Input Tokens": 1050000,
                            "Cost": {"Input Token": [4, 8], "Output Token": [20, 30], "Cached Read": [0.4, 0.8], "30m Cached Writes": [5, 10], "12h Cached Writes": [10, 20]},
                            "Reasoning": ["none", "low", "medium", "high", "xhigh", "max"],
                            "TPM": 1000000
                        },
                        "gpt-5.6-terra":{
                            "Maximum Input Tokens": 1050000,
                            "Cost": {"Input Token": [2, 4], "Output Token": [12, 18], "Cached Read": [0.2, 0.4], "30m Cached Writes": [2.5, 5], "12h Cached Writes": [5, 10]},
                            "Reasoning": ["none", "low", "medium", "high", "xhigh", "max"],
                            "TPM": 1000000
                        },
                        "gpt-5.6-luna":{
                            "Maximum Input Tokens": 1050000,
                            "Cost": {"Input Token": [0.2, 0.4], "Output Token": [1.2, 1.8], "Cached Read": [0.02, 0.04], "30m Cached Writes": [0.25, 0.5], "12h Cached Writes": [0.5, 1]},
                            "Reasoning": ["none", "low", "medium", "high", "xhigh", "max"],
                            "TPM": 2000000
                        },
                        "gpt-5.5":{
                            "Maximum Input Tokens": 1050000,
                            "Cost": {"Input Token": [5, 10], "Output Token": [30, 45], "Cached Read": [0.5, 1], "30m Cached Writes": [0, 0], "12h Cached Writes": [0, 0]},
                            "Reasoning": ["none", "low", "medium", "high", "xhigh"],
                            "TPM": 1000000
                        },
                        "gpt-5.4":{
                            "Maximum Input Tokens": 1050000,
                            "Cost": {"Input Token": [2.5, 5], "Output Token": [15, 22.5], "Cached Read": [0.25, 0.5], "30m Cached Writes": [0, 0], "12h Cached Writes": [0, 0]},
                            "Reasoning": ["none", "low", "medium", "high", "xhigh"],
                            "TPM": 1000000
                        },
                        "gpt-5.2":{
                            "Maximum Input Tokens": 400000,
                            "Cost": {"Input Token": [1.75, 1.75], "Output Token": [14, 14], "Cached Read": [0.175, 0.175], "30m Cached Writes": [0, 0], "12h Cached Writes": [0, 0]},
                            "Reasoning": ["none", "low", "medium", "high", "xhigh"],
                            "TPM": 1000000
                        },
                        "gpt-audio-1.5":{
                            "Maximum Input Tokens": 128000,
                            "Cost": {"Audio": [32, 64], "Text": [2.5, 10], "Cached Read": [0, 0], "Cached Writes": [0, 0]},
                            "TPM": 200000
                        },
                        "gpt-transcribe":{
                            "Maximum Input Tokens": 128000,
                            "Cost": {"Audio Duration": 0.0045},
                            "TPM": 2000000
                        },
                        "gemini-4-argon":{
                            "Maximum Input Tokens": 1048576,
                            "Cost": {"Input Token": [2, 2], "Output Token": [10, 10], "Cached Read": [0.1, 0.1]},
                            "Reasoning": ["low", "medium", "high"],
                            "TPM": 2000000
                        },
                        "gemini-4-hydrogen":{
                            "Maximum Input Tokens": 1048576,
                            "Cost": {"Input Token": [1.5, 1.5], "Output Token": [7.5, 7.5], "Cached Read": [0.075, 0.075]},
                            "Reasoning": ["low", "medium", "high", "xhigh"],
                            "TPM": 2000000
                        },
                        "gemini-4-neo":{
                            "Maximum Input Tokens": 1048576,
                            "Cost": {"Input Token": [3, 3], "Output Token": [15, 15], "Cached Read": [0.15, 0.15]},
                            "Reasoning": ["low", "medium", "high", "xhigh"],
                            "TPM": 2000000
                        },
                        "gemini-4-carbon":{
                            "Maximum Input Tokens": 1048576,
                            "Cost": {"Input Token": [2, 2], "Output Token": [10, 10], "Cached Read": [0.10, 0.10]},
                            "Reasoning": ["low", "medium", "high"],
                            "TPM": 2000000
                        },
                        "gemini-3.8-flash":{
                            "Maximum Input Tokens": 1048576,
                            "Cost": {"Input Token": [0.75, 0.75], "Output Token": [7.5, 7.5], "Cached Read": [0.075, 0.075]},
                            "Reasoning": ["low", "medium", "high"],
                            "TPM": 2000000
                        },
                        "gemini-3.6-flash":{
                            "Maximum Input Tokens": 1048576,
                            "Cost": {"Input Token": [0.75, 0.75], "Output Token": [7.5, 7.5], "Cached Read": [0.075, 0.075]},
                            "Reasoning": ["minimal", "low", "medium", "high"],
                            "TPM": 2000000
                        },
                       "gemini-3.8-flash-tts":{
                            "Maximum Input Tokens": 8192,
                            "Cost": {"Input Token": [0.5, 0.5], "Output Token": [9, 9], "Cached Read": [0, 0]},
                            "TPM": 10000
                       },
                      "gemini-3.5-transcribe":{
                            "Cost": {"Input Token": [2, 2], "Output Token": [12, 12], "Cached Read": [0, 0]},
                            "TPM": 100000
                       },
                    }
DEFAULT_GPT_MODEL = "gpt-5.6-luna"
DEFAULT_GEMINI_MODEL = "gemini-3.8-flash"
DEFAULT_LLM_PROVIDER = "Google Gemini"
WEEKLY_LLM_USAGE_LIMIT = 5 # Limit to $5 per member weekly for using any LLM API, you can adjust according to your budget
OVERALL_LLM_USAGE_LIMIT = 20 # Limit to $20 per month for all of Samson LLM API usage, you can adjust according to your budget

"""Initializing Openai and Google Gemini and setting up Discord Intents for Samson"""
OPENAI_LLM = AsyncOpenAI(api_key=os.environ.get("SAMSON_OPENAI_API"), timeout=300, max_retries=0)
GEMINI_LLM = genai.Client(api_key=os.environ.get("SAMSON_GEMINI_API"), http_options=HttpOptions(timeout=300000, api_version='v1beta', retry_options=HttpRetryOptions(attempts=0)))
USER_LLM_REQUEST_LOCK = {} # Control multiple user LLM API request
intents = discord.Intents.all()
Samson = commands.Bot(command_prefix='/', intents=intents)

"""Initializing asyncio locks for Thread-Safe File I/O to prevent race conditions"""
ConfigLock = asyncio.Lock()
GPTandGeminiLock = asyncio.Lock()
TaskLogLock = asyncio.Lock()
AppCommandLogLock = asyncio.Lock()
YearlyCSVLock = asyncio.Lock()
MonthlyCSVLock = asyncio.Lock()

"""Getting Current Time Value"""
ct = time.ctime(time.time()).split()
previousMonth = ct[1]
previousDate = ct[2]
previousYear = ct[4]
if not os.path.exists(f"{LLM_USAGE_LOG_DIR}{previousYear}"):
    os.mkdir(f"{LLM_USAGE_LOG_DIR}{previousYear}")
if not os.path.exists(f"{LLM_USAGE_LOG_DIR}{previousYear}/{previousMonth}"):
    os.mkdir(f"{LLM_USAGE_LOG_DIR}{previousYear}/{previousMonth}")


"""Loading Configuration File"""
with open(CONFIG_FILE_PATH, "r") as readFile:
    SamsonConfig = json.load(readFile)
print(f"Samson configuration file successfully loaded!")


@Samson.event
async def on_ready():
    await Samson.wait_until_ready()
    print(f"Logged in as {Samson.user} (ID: {Samson.user.id})")
    print("Knight Samson is ONLINE!")

    #  Synced all commands -> Add new command if not already existed, else update the pre-existing command
    await Samson.tree.sync()
    SynedCmds = await Samson.tree.fetch_commands()
    for cmd in SynedCmds:
        print(f"Synced command /{cmd.name}")

    print(f"Commands are updated and ready to use!")

    async with ConfigLock:
        if not SamsonConfig.get(str(Samson.application_id), ""):
            SamsonConfig[str(Samson.application_id)] = {"Current LLM Usage": 0, "Current Google Search Tool Call": 0}

        NewUserAddedLogMessage = ''
        PreviousUserRemovedLogMessage = ''
        # Checking if member no longer in any mutual servers with Samson
        currentExistingMemberIDStillHaveMutualServer = {}
        for memberID in SamsonConfig.keys():
            if memberID not in [str(Samson.application_id), str(OWNER_DISCORD_USER_ID)]: # Excluding the bot ID and it owner ID
                currentExistingMemberIDStillHaveMutualServer[memberID] = False

        for guild in Samson.guilds:
            for member in guild.members:
                currentExistingMemberIDStillHaveMutualServer[str(member.id)] = True
                if not SamsonConfig.get(str(member.id), ""):
                    SamsonConfig[str(member.id)] = {"Current command usage limit": COMMAND_USAGE, "Samson Roleplay": "Medieval", "Banned Application Commands": [], "OpenAI Model": DEFAULT_GPT_MODEL, "OpenAI Reasoning Effort": "medium", "Gemini Model": DEFAULT_GEMINI_MODEL, "Gemini Reasoning Effort": "medium", "Latest OpenAI Conversation ID": {"Medieval": "", "Futuristic": "", "Romantic": "", "Modern Day": "", "Military": "", "Horror": "", "Fitness Coach": "", "Viking": "", "Samurai": "", "Comedian": "", "Pirate": "", "Magician": "", "Caveman": ""}, "Latest Gemini Conversation ID": {"Medieval": "", "Futuristic": "", "Romantic": "", "Modern Day": "", "Military": "", "Horror": "", "Fitness Coach": "", "Viking": "", "Samurai": "", "Comedian": "", "Pirate": "", "Magician": "", "Caveman": ""}, "Preferred LLM Provider": DEFAULT_LLM_PROVIDER, "Current LLM Usage": 0}
                    print(f"Adding user ID: {member.id} to Samson Configuration File!")
                    NewUserAddedLogMessage += f"- New User `{member.name}` **(ID {member.id})** From Mutual Server `{guild.name}` **(ID {guild.id})** was `ADDED` to Samson Configuration File!\n"

        for memberID, stillMutual in currentExistingMemberIDStillHaveMutualServer.items():
            if not stillMutual:
                SamsonConfig.pop(str(memberID), None)
                print(f"Removing user ID: {memberID} from Samson Configuration File!")
                PreviousUserRemovedLogMessage += f"- Samson No Longer Shared Any Mutual Server With User ID `{memberID}` - User is now removed from Samson Configuration File!\n"

        async with aiofiles.open(CONFIG_FILE_PATH, "w") as file:
            await file.write(json.dumps(SamsonConfig, indent=4))

        if NewUserAddedLogMessage or  PreviousUserRemovedLogMessage:
            logMessage = f"# {time.ctime(time.time())}\n\n---\n\n"
            if NewUserAddedLogMessage:
                logMessage += f"## New Users Added To Samson Configuration File\n{NewUserAddedLogMessage}"
            if PreviousUserRemovedLogMessage:
                logMessage += f"## Previous Users Removed From Samson Configuration File\n{PreviousUserRemovedLogMessage}"
            logMessage += "\n---\n\n"
            await TaskLogging(logMessage)

    update_user_command_limit_and_llm_usage.start()


async def calculateUsageCost(model: str, LLMResponse: Any) -> float:
    """
    Description: Calculate the usage cost of the LLM model based on the model response. If successful, the usage data is updated.
    :param model: LLM Model
    :param LLMResponse: The LLM response Object
    :return: The final calculated usage cost
    """
    if model.startswith("gpt"):
        if model == "gpt-audio-1.5":
            totalInputTextTokens = LLMResponse.usage.prompt_tokens_details.text_tokens
            totalInputAudioTokens = LLMResponse.usage.prompt_tokens_details.audio_tokens
            totalOutputTextTokens = LLMResponse.usage.completion_tokens_details.text_tokens
            totalOutputAudioTokens = LLMResponse.usage.completion_tokens_details.audio_tokens
            totalInputTextTokensCost = (totalInputTextTokens / 1000000) * LLM_MODEL_INFORMATION[model]["Cost"]["Text"][0]
            totalInputAudioTokensCost = (totalInputAudioTokens / 1000000) * LLM_MODEL_INFORMATION[model]["Cost"]["Audio"][0]
            totalOutputTextTokensCost = (totalOutputTextTokens/ 1000000) * LLM_MODEL_INFORMATION[model]["Cost"]["Text"][1]
            totalOutputAudioTokensCost = (totalOutputAudioTokens / 1000000) * LLM_MODEL_INFORMATION[model]["Cost"]["Audio"][1]
            totalCost = totalInputTextTokensCost + totalInputAudioTokensCost + totalOutputTextTokensCost + totalOutputAudioTokensCost
            totalCost = round(totalCost, 5)
            await writingLLMUsageCsv(f"{LLM_USAGE_LOG_DIR}LLMMonthlyUsage.csv", "a", [f"{time.ctime(time.time()).split()[1]} {time.ctime(time.time()).split()[2]}", LLMResponse.usage.prompt_tokens, LLMResponse.usage.completion_tokens, model, totalCost], MonthlyCSVLock)
            await writingLLMUsageCsv(f"{LLM_USAGE_LOG_DIR}LLMYearlyUsage.csv", "a", [f"{time.ctime(time.time()).split()[1]} {time.ctime(time.time()).split()[2]}", LLMResponse.usage.prompt_tokens, LLMResponse.usage.completion_tokens, model, totalCost], YearlyCSVLock)
            return totalCost
        else:
            if getattr(LLMResponse, "usage", None):
                if getattr(LLMResponse.usage, "type", None): # Audio Transcribe Response
                    if LLMResponse.usage.type == 'duration':
                        if getattr(LLMResponse.usage, "seconds", None):
                            totalCost = (LLMResponse.usage.seconds / 60) * 0.0045 # OpenAI charges based on the audio duration at 0.0045/minute
                            totalCost = round(totalCost, 5)
                            await writingLLMUsageCsv(f"{LLM_USAGE_LOG_DIR}LLMMonthlyUsage.csv", "a", [f"{time.ctime(time.time()).split()[1]} {time.ctime(time.time()).split()[2]}", 0, 0, model, totalCost], MonthlyCSVLock)
                            await writingLLMUsageCsv(f"{LLM_USAGE_LOG_DIR}LLMYearlyUsage.csv", "a", [f"{time.ctime(time.time()).split()[1]} {time.ctime(time.time()).split()[2]}", 0, 0, model, totalCost], YearlyCSVLock)
                            return totalCost
                        else:
                            print(f"LLM Model {model} response usage type is duration but no seconds value was provided! Can't update LLM Usage data!")
                            return 0.0
                    else:
                        print(f"Can't determine LLM Model {model} response usage type! Can't update LLM Usage data!")
                        return 0.0
                else:
                    totalInputTokens = LLMResponse.usage.input_tokens
                    totalOutputTokens = LLMResponse.usage.output_tokens
                    inputTokenCostIndex = 1 if totalInputTokens > 272000 else 0
                    outputTokenCostIndex = 1 if totalOutputTokens > 272000 else 0
                    totalCachedReadTokens = LLMResponse.usage.input_tokens_details.cached_tokens
                    try:
                        total30mCachedWriteTokens = LLMResponse.usage.input_tokens_details.cache_write_tokens_details.get("ttl_30m_tokens", 0)
                    except Exception:
                        try:
                            total30mCachedWriteTokens = LLMResponse.usage.input_tokens_details.cache_write_tokens_details.ttl_30m_tokens
                        except Exception:
                            total30mCachedWriteTokens = 0
                    try:
                        total12hCachedWriteTokens = LLMResponse.usage.input_tokens_details.cache_write_tokens_details.get("ttl_12h_tokens", 0)
                    except Exception:
                        try:
                            total12hCachedWriteTokens = LLMResponse.usage.input_tokens_details.cache_write_tokens_details.ttl_12h_tokens
                        except Exception:
                            total12hCachedWriteTokens = 0
                    totalRawInputTokens = totalInputTokens - (totalCachedReadTokens + total30mCachedWriteTokens + total12hCachedWriteTokens)
                    totalRawInputTokenCost = (totalRawInputTokens / 1000000) * LLM_MODEL_INFORMATION[model]["Cost"]["Input Token"][inputTokenCostIndex]
                    totalCachedReadTokenCost = (totalCachedReadTokens / 1000000) * LLM_MODEL_INFORMATION[model]["Cost"]["Cached Read"][inputTokenCostIndex]
                    total30mCachedWriteTokenCost = (total30mCachedWriteTokens / 1000000) * LLM_MODEL_INFORMATION[model]["Cost"]["30m Cached Writes"][inputTokenCostIndex]
                    total12hCachedWriteTokenCost = (total12hCachedWriteTokens / 1000000) * LLM_MODEL_INFORMATION[model]["Cost"]["12h Cached Writes"][inputTokenCostIndex]
                    totalOutputTokenCost = (totalOutputTokens / 1000000) * LLM_MODEL_INFORMATION[model]["Cost"]["Output Token"][outputTokenCostIndex]
                    totalCost = totalRawInputTokenCost + totalCachedReadTokenCost + total30mCachedWriteTokenCost + total12hCachedWriteTokenCost + totalOutputTokenCost
                    totalCost = round(totalCost, 5)
                    await writingLLMUsageCsv(f"{LLM_USAGE_LOG_DIR}LLMMonthlyUsage.csv", "a", [f"{time.ctime(time.time()).split()[1]} {time.ctime(time.time()).split()[2]}", totalInputTokens, totalOutputTokens, model, totalCost], MonthlyCSVLock)
                    await writingLLMUsageCsv(f"{LLM_USAGE_LOG_DIR}LLMYearlyUsage.csv", "a", [f"{time.ctime(time.time()).split()[1]} {time.ctime(time.time()).split()[2]}", totalInputTokens, totalOutputTokens, model, totalCost], YearlyCSVLock)
                    return totalCost
            else:
                print(f"LLM Model {model} response has no usage attribute! Can't update LLM Usage data!")
                return 0.0
    else:
        if getattr(LLMResponse, "usage", None):
            totalInputTokens = LLMResponse.usage.total_input_tokens
            totalOutputTokens = LLMResponse.usage.total_output_tokens
            if getattr(LLMResponse.usage, "total_cached_tokens", None):
                totalCachedReadTokens = LLMResponse.usage.total_cached_tokens
            else:
                totalCachedReadTokens = 0
            totalRawInputTokens = totalInputTokens - totalCachedReadTokens
            totalRawInputTokenCost = (totalRawInputTokens / 1000000) * LLM_MODEL_INFORMATION[model]["Cost"]["Input Token"][0]
            totalCachedReadTokenCost = (totalCachedReadTokens / 1000000) * LLM_MODEL_INFORMATION[model]["Cost"]["Cached Read"][0]
            totalOutputTokenCost = (totalOutputTokens / 1000000) * LLM_MODEL_INFORMATION[model]["Cost"]["Output Token"][0]
            totalCost = totalRawInputTokenCost + totalCachedReadTokenCost + totalOutputTokenCost
            totalCost = round(totalCost, 5)
            await writingLLMUsageCsv(f"{LLM_USAGE_LOG_DIR}LLMMonthlyUsage.csv", "a", [f"{time.ctime(time.time()).split()[1]} {time.ctime(time.time()).split()[2]}", totalInputTokens, totalOutputTokens, model, totalCost], MonthlyCSVLock)
            await writingLLMUsageCsv(f"{LLM_USAGE_LOG_DIR}LLMYearlyUsage.csv", "a", [f"{time.ctime(time.time()).split()[1]} {time.ctime(time.time()).split()[2]}", totalInputTokens, totalOutputTokens, model, totalCost], YearlyCSVLock)
            return totalCost
        else:
            print(f"LLM Model {model} response has no usage attribute! Can't update LLM Usage data!")
            return 0.0


def plotBarCharts(datasets: list[dict], xLabels: list[str], suptitle: str, savePath: str) -> None:
    """
    Description: Plotting three bar charts representing Total Input Tokens, Total Output Tokens and Total Costs
    :param datasets: The list of all y values for each bar chart
    :param xLabels: The x label for each bar chart
    :param suptitle: The Main Title for all the bar charts
    :param savePath: The path to save the bar charts
    :return: None, the bar charts will be saved in the savePath
    """
    def formatFinalValue(val):
        if val == int(val):
            return f"{int(val):,}"
        else:
            return str(val)
    x = np.arange(len(xLabels))
    barWidth = 0.55
    fig, axes = plt.subplots(3, 1, figsize=(13, 13))
    fig.patch.set_facecolor("#F7F8FA")
    fig.suptitle(suptitle, fontsize=17, fontweight="bold", color="#1E2A3A", y=0.98)
    for ax, ds in zip(axes, datasets):
        values = ds["values"]
        color = ds["color"]
        max_v = max(values) if any(v > 0 for v in values) else 1
        bars = ax.bar(x, values, width=barWidth, color=color, alpha=0.88, edgecolor="white", linewidth=0.8, zorder=3)
        ax.set_facecolor("#F7F8FA")
        if ds["title"] == "Total Input Tokens":
            title = f"Total Input Tokens: {formatFinalValue(sum(values))} tokens"
        elif ds["title"] == "Total Output Tokens":
            title = f"Total Output Tokens: {formatFinalValue(sum(values))} tokens"
        else:
            title = f"Total Cost: ${formatFinalValue(round(sum(values), 5))}"
        ax.set_title(title, fontsize=13, fontweight="bold", color="#1E2A3A", pad=8, loc="left")
        ax.set_xticks(x)
        ax.set_xticklabels(xLabels, fontsize=10, color="#444")
        ax.tick_params(axis="y", labelsize=9, colors="#666")
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
        ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#DDD")
        ax.yaxis.grid(True, color="#E0E0E0", linewidth=0.7, zorder=0)
        ax.set_axisbelow(True)
        ax.tick_params(axis="x", length=0)
        for bar, val in zip(bars, values):
            if val > 0:
                ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + max_v * 0.015, f"{val:,}", ha="center", va="bottom", fontsize=7.5, color="#333", fontweight="500")
        for i, val in enumerate(values):
            if val == 0:
                ax.axvspan(i - barWidth / 2, i + barWidth / 2, color="#E8E8E8", alpha=0.5, zorder=1)
    plt.savefig(savePath, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def plotModelCalls(LLMModels: list[str], LLMModelUses: list[int], savePath: str):
    """
    Description: Plotting a single bar chart showing the total calls per LLM models each month
    :param LLMModels: The list of all the LLM models that has been used at least one
    :param LLMModelUses: The usage value of each LLM models
    :param savePath: The path to save the bar chart
    :return: None, the bar chart will be saved in the savePath
    """

    x = np.arange(len(LLMModels))
    max_val = max(LLMModelUses) if any(LLMModelUses) else 2

    fig, ax = plt.subplots(figsize=(10, 7))
    fig.patch.set_facecolor("#F7F8FA")

    bars = ax.bar(LLMModels, LLMModelUses, width=0.55, color="Purple", alpha=0.88, edgecolor="white", linewidth=0.8, zorder=3)
    ax.set_facecolor("#F7F8FA")
    ax.set_title("LLM Model Calls", fontsize=13, fontweight="bold", color="#1E2A3A", pad=8, loc="left")
    ax.set_xticks(x)
    ax.set_xticklabels(LLMModels, fontsize=10, color="#444", rotation=40, ha="right")
    ax.tick_params(axis="y", labelsize=9, colors="#666")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#DDD")
    ax.yaxis.grid(True, color="#E0E0E0", linewidth=0.7, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", length=0)
    for bar, val in zip(bars, LLMModelUses):
        if val > 0:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + max_val * 0.015,f"{val:,}", ha="center", va="bottom", fontsize=7.5, color="#333", fontweight="500")

    for i, val in enumerate(LLMModelUses):
        if val == 0:
            ax.axvspan(i - 0.55 / 2, i + 0.55 / 2, color="#E8E8E8", alpha=0.5, zorder=1)
    ax.set_ylim(0, max_val * 1.35)
    plt.savefig(savePath, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


async def writingLLMUsageCsv(csvPath: str, mode: Literal['w', 'a'], data: list, ObjectLock: asyncio.locks.Lock) -> None:
    """
    Description: Executing read and write only operation on the csv files related to logging Samson LLM Usage
    :param csvPath: The path to the csv file
    :param mode: Must be 'w' or 'a'
    :param data: The data to write
    :param ObjectLock: Object lock on write operation to prevent race condition
    :return: None
    """
    async with ObjectLock:
        async with aiofiles.open(csvPath, mode) as f:
            csvWriter = AsyncWriter(f)
            await csvWriter.writerow(data)


async def TaskLogging(logData: str) -> None:
    """
    Description: Logging all Samson cron tasks
    :param logData: The data to log
    :return: None
    """
    async with TaskLogLock:
        async with aiofiles.open(SCHEDULED_TASK_LOG, 'a') as logFile:
            await logFile.write(logData)


async def DiscordApplicationCommandLog(ctx, appCommand: str, commandStatus: str) -> None:
    """
    Description: Logging all Samson Discord Application Command Invocation
    :param ctx: The context to log
    :param appCommand: The app command to log
    :param commandStatus: The status of the command
    :return: None
    """
    async with AppCommandLogLock:
        async with aiofiles.open(APPLICATION_COMMAND_LOG, 'a') as logFile:
            await logFile.write(
                  f"# {time.ctime(time.time())}\n\n---\n\n"
                  f"- **Application Command:** `{appCommand}`\n"
                  f"- **Discord User:** `{ctx.user.name}`\n"
                  f"- **Discord User ID:** `{ctx.user.id}`\n"
                  f"- **Server:** `{ctx.guild.name if ctx.guild else 'Private DM'}`\n"
                  f"- **Server ID:** `{ctx.guild.id if ctx.guild else 'NONE'}`\n"
                  f"- **Server Channel:** `{ctx.channel.name if not str(ctx.channel).startswith("Direct Message") else 'Private DM Channel'}`\n"
                  f"- **Server Channel ID:** `{ctx.channel.id if not str(ctx.channel).startswith("Direct Message") else 'None'}`\n"
                  f"- **Command Status:** `{commandStatus}`\n\n---\n\n"
            )

async def LogLLMResponses(ctx, model: str, usage: Any, totalCost: float, userPrompt: str, llmResponse: str, channelType: Literal["Private DM", "Public Discord Server"], fileAttachment: str="") -> None:
    """
    Description: Logging all OpenAI and Gemini REST API responses
    :param ctx: Discord Context
    :param model: Model name
    :param usage: The LLM output usage data
    :param totalCost: Total response cost
    :param userPrompt: User prompt
    :param llmResponse: LLM response
    :param channelType: Type of channel
    :param fileAttachment: Did the user include an attachment file with the prompt?
    :return: None
    """
    if channelType == "Private DM":
        userName = ctx.author.name
        userID = ctx.author.id
    else:
        userName = ctx.user.name
        userID = ctx.user.id
    logMessage = (f"# {time.ctime(time.time())}\n\n---\n\n"
                  f"## Interaction Metadata\n\n"
                  f"| Property | Value |\n"
                  f"|:---|:---|\n"
                  f"| **Discord User** | `{userName}` |\n"
                  f"| **Discord User ID** | `{userID}` |\n"
                  f"| **Channel Type** | `{channelType}` |\n")
    if channelType == "Public Discord Server":
        logMessage += ( f"| **Server Name** | `{ctx.guild.name}` |\n"
                        f"| **Server ID** | `{ctx.guild.id}` |\n")
    logMessage += f"| **LLM Model ID** | `{model}` |\n"

    if usage:
        if model.startswith("gpt"):
            if model not in ["gpt-audio-1.5", "gpt-transcribe"]:
                # https://developers.openai.com/api/reference/python/resources/responses
                # https://developers.openai.com/api/docs/guides/tools-web-search?api-mode=responses&lang=python
                # https://developers.openai.com/api/docs/pricing#built-in-tools
                if getattr(usage, "tool_usage", None):
                    toolUsage = usage.tool_usage
                    if getattr(toolUsage, "web_search", None):
                        logMessage += f"| **Total Web Search Queries** | `{toolUsage.web_search.num_requests:,}` |\n"
                        totalCost += toolUsage.web_search.num_requests * 0.01
                usage = usage.usage
                logMessage += f"| **Total Input Tokens** | `{usage.input_tokens:,}` |\n"
                if getattr(usage, "input_tokens_details", None):
                    inputTokensDetails = usage.input_tokens_details
                    if getattr(inputTokensDetails, "cached_tokens", None):
                        logMessage += f"| **Total Cached Read Tokens** | `{inputTokensDetails.cached_tokens:,}` |\n"
                    if getattr(inputTokensDetails, "cache_write_tokens_details", None):
                        try:
                            logMessage += (f"| **Total Cached 30m Write Tokens** | `{inputTokensDetails.cache_write_tokens_details.get("ttl_30m_tokens", 0):,}` |\n"
                                           f"| **Total Cached 12h Write Tokens** | `{inputTokensDetails.cache_write_tokens_details.get("ttl_12h_tokens", 0):,}` |\n")
                        except Exception:
                            logMessage += (f"| **Total Cached 30m Write Tokens** | `{inputTokensDetails.cache_write_tokens_details.ttl_30m_tokens:,}` |\n"
                                           f"| **Total Cached 12h Write Tokens** | `{inputTokensDetails.cache_write_tokens_details.ttl_12h_tokens:,}` |\n")
                logMessage += f"| **Total Output Tokens** | `{usage.output_tokens:,}` |\n"
                if getattr(usage, "output_tokens_details", None):
                    outputTokensDetails = usage.output_tokens_details
                    if getattr(outputTokensDetails, "reasoning_tokens", None):
                        logMessage += f"| **Total Reasoning Tokens** | `{outputTokensDetails.reasoning_tokens:,}` |\n"
                logMessage += f"| **Total Tokens** | `{usage.total_tokens:,}` |\n"
            else:
                # https://developers.openai.com/api/reference/python/resources/chat/subresources/completions/methods/create
                if model == "gpt-audio-1.5":
                    logMessage += (f"| **Total Input Text Tokens** | `{usage.prompt_tokens_details.text_tokens:,}` |\n"
                                   f"| **Total Input Audio Tokens** | `{usage.prompt_tokens_details.audio_tokens:,}` |\n"
                                   f"| **Total Output Text Tokens** | `{usage.completion_tokens_details.text_tokens:,}` |\n"
                                   f"| **Total Output Audio Tokens** | `{usage.completion_tokens_details.audio_tokens:,}` |\n"
                                   f"| **Total Tokens** | `{usage.total_tokens:,}` |\n")
                else:
                    logMessage += f"| **Input Audio Duration** | `{usage.seconds:,} seconds` |\n"
        elif model.startswith("gemini"):

            # https://docs.cloud.google.com/gemini-enterprise-agent-platform/reference/rest/v1beta1/Usage
            logMessage += f"| **Total Input Tokens** | `{usage.total_input_tokens:,}` |\n"
            inputTokensByModality = usage.input_tokens_by_modality
            if inputTokensByModality:
                for modality in inputTokensByModality:
                    logMessage += f"| **Total Input {modality.modality} Tokens** | `{modality.tokens:,}` |\n"
            if getattr(usage, "total_cached_tokens", None):
                logMessage += f"| **Total Cached Read Tokens** | `{usage.total_cached_tokens:,}` |\n"
                cachedTokensByModality = usage.cached_tokens_by_modality
                if cachedTokensByModality:
                    for modality in cachedTokensByModality:
                        logMessage += f"| **Total Cached {modality.modality} Tokens** | `{modality.tokens:,}` |\n"

            logMessage += f"| **Total Output Tokens** | `{usage.total_output_tokens:,}` |\n"
            outputTokensByModality = usage.output_tokens_by_modality
            if outputTokensByModality:
                for modality in outputTokensByModality:
                    logMessage += f"| **Total Output {modality.modality} Tokens** | `{modality.tokens:,}` |\n"
            logMessage += f"| **Total Tokens** | `{usage.total_tokens:,}` |\n"
            if getattr(usage, "total_thought_tokens", None):
                logMessage += f"| **Total Thought Tokens** | `{usage.total_thought_tokens:,}` |\n"

    logMessage += (f"| **Total Cost** | `${totalCost}` |\n"
                   f"| **File Attachment** | `{fileAttachment if fileAttachment else 'None'}` |\n\n---\n\n"
                   f"## User Input\n\n{userPrompt or 'No Text Input!'}\n\n---\n\n"
                   f"## LLM Response\n\n{llmResponse or 'No Text Response!'}\n\n---\n\n")


    async with GPTandGeminiLock:
        async with aiofiles.open(LLM_RESPONSE_LOG, 'a') as logFile:
            await logFile.write(logMessage)


async def CheckingUserCurrentCommandUsage(userid: int) -> bool:
    """
    Description: Checking member current command usage to use Samson application commands
    :param userid: Member Discord user ID
    :return: True, if user usage is not 0, else False
    """
    async with ConfigLock:
        if userid == OWNER_DISCORD_USER_ID: # Bot owner has no limit
            return True
        if SamsonConfig[str(userid)]["Current command usage limit"] > 0:
            SamsonConfig[str(userid)]["Current command usage limit"] -= 1
            async with aiofiles.open(CONFIG_FILE_PATH, "w") as file:
                await file.write(json.dumps(SamsonConfig, indent=4))
            return True
        return False


async def gpt_text_and_picture_inputs_only(ctx, userPrompt: str, model: str, reasoning: str, instructions: str, fileUpload: list, channelType: Literal["Public Discord Server", "Private DM"]) -> str:
    """
    Description: REST API call to OpenAI model for chat and picture prompt
    :param ctx: Discord context
    :param userPrompt: User's prompt
    :param model: OpenAI model being requested to answer the prompt
    :param reasoning: The Reasoning effort
    :param instructions: System instructions
    :param fileUpload: None, if no file is being uploaded, else the content/path of the file
    :param channelType: Channel type
    :return: API response from OpenAI model
    """
    userID = str(ctx.author.id) if channelType == "Private DM" else str(ctx.user.id)

    if not USER_LLM_REQUEST_LOCK.get(f"{userID}OpenAI", None):
        USER_LLM_REQUEST_LOCK[f"{userID}OpenAI"] = asyncio.Lock()

    try:
        async with USER_LLM_REQUEST_LOCK[f"{userID}OpenAI"]:
            fileAttachment = ''
            if not fileUpload:
                promptInput = userPrompt
            else:
                if fileUpload[1] == "IMAGE":
                    promptInput = [{"role": "user", "content": [{"type": "input_text", "text": userPrompt}, {"type": "input_image", "image_url": f"data:image/png;base64,{fileUpload[0]}"}]}]
                    fileAttachment = "1 image file"
                else:
                    promptInput = [{"role": "user", "content": [{"type": "input_text", "text": userPrompt}, {"type": "input_file", "filename": f"{random.randint(0,99999)}.pdf", "file_data": f"data:application/pdf;base64,{fileUpload[0]}"}]}]
                    fileAttachment = "1 PDF file"
            lastResponseID = SamsonConfig[userID]["Latest OpenAI Conversation ID"][SamsonConfig[userID]["Samson Roleplay"]] or None
            totalInputToken = (await OPENAI_LLM.responses.input_tokens.count(model=model, instructions=instructions, input=promptInput, reasoning={"effort": reasoning}, previous_response_id=lastResponseID)).input_tokens
            if totalInputToken > LLM_MODEL_INFORMATION[model]["Maximum Input Tokens"] or totalInputToken > LLM_MODEL_INFORMATION[model]["TPM"]:
                if totalInputToken > LLM_MODEL_INFORMATION[model]["Maximum Input Tokens"]:
                    return f"YOUR PROMPT TOTAL TOKENS -> {totalInputToken} TOKENS EXCEEDING THE MODEL {model} INPUT TOKEN LIMIT OF {LLM_MODEL_INFORMATION[model]["Maximum Input Tokens"]} TOKENS!"
                else:
                    return f"YOUR PROMPT TOTAL TOKENS -> {totalInputToken} TOKENS EXCEEDING THE MODEL {model} TPM limit OF {LLM_MODEL_INFORMATION[model]["TPM"]} TOKENS!"
            else:
                try:
                    response = await OPENAI_LLM.responses.create(model=model, previous_response_id=lastResponseID, instructions=instructions, input=promptInput,reasoning={"effort": reasoning, "summary": "auto"}, tools=[{"type": "web_search"}], store=True) # Tell OpenAI to store the conversation in their server
                    totalCost = await calculateUsageCost(model, response)
                    async with ConfigLock:
                        SamsonConfig[userID]["Latest OpenAI Conversation ID"][SamsonConfig[userID]["Samson Roleplay"]] = response.id
                        SamsonConfig[userID]["Current LLM Usage"] += totalCost
                        SamsonConfig[str(Samson.application_id)]["Current LLM Usage"] += totalCost
                        async with aiofiles.open(CONFIG_FILE_PATH, "w") as file:
                            await file.write(json.dumps(SamsonConfig, indent=4))

                    finalResponseToSend = response.output_text or f"{model} returns an empty response!"
                    reasoningSummaryLog = f"### Internal Thinking Summary\n\n---\n\n"
                    responseToUserLog = f"### Final Response To User\n\n---\n\n"

                    for item in response.output:
                        if item.type == "reasoning" and item.summary:
                            for summary_part in item.summary:
                                reasoningSummaryLog += f"{summary_part.text}"
                            reasoningSummaryLog += f"{'\n\n' if reasoningSummaryLog[-2:] != '\n\n' else ''}---\n\n"

                        if item.type == 'web_search_call':
                            if getattr(item, 'action', None):
                                if getattr(item.action, 'type', None):
                                    if item.action.type == 'search':
                                        if getattr(item.action, 'query', None):
                                            reasoningSummaryLog += f"- **Web Search Queries:** `{item.action.query}`\n\n---\n\n"
                                    if item.action.type == 'open_page':
                                        if getattr(item.action, 'url', None):
                                            reasoningSummaryLog += f"- **Opening Web Page:** `{item.action.url}`\n\n---\n\n"

                        sourceReference = 1
                        if item.type == "message":
                            for content_block in item.content:
                                if content_block.type == "output_text":
                                    responseToUserLog +=  content_block.text
                                    if content_block.annotations:
                                        responseToUserLog += "\n\n### Citations"
                                        for annotation in content_block.annotations:
                                            if annotation.type == "url_citation":
                                                responseToUserLog += f"\n\n[{sourceReference}]  [{annotation.title}]({annotation.url})"
                                                sourceReference += 1
                    await LogLLMResponses(ctx, model, response, totalCost, userPrompt, reasoningSummaryLog + responseToUserLog, channelType, fileAttachment)
                    return finalResponseToSend

                except Exception as e:
                    await LogLLMResponses(ctx, model, None, 0, userPrompt, str(e), channelType, fileAttachment)
                    return f"THERE WAS AN ERROR WHILE PROCESSING THIS COMMAND! PLEASE TRY THE COMMAND AGAIN!"
    finally:
        if USER_LLM_REQUEST_LOCK.get(f"{userID}OpenAI", None):
            del USER_LLM_REQUEST_LOCK[f"{userID}OpenAI"]


async def gemini_text_and_picture_and_audio_only(ctx, userInput: dict, model: str, thinking: Literal["minimal", "low", "medium", "high", "xhigh"], instructions: str, channelType: Literal["Public Discord Server", "Private DM"]) -> str:
    """
    Description: REST API call to Gemini model for chat, picture,and audio prompt
    :param ctx: Discord Context
    :param userInput: User's input data (Image, Audio or Text)
    :param model: Gemini model being requested to answer the prompt
    :param thinking: Thinking level being requested
    :param instructions: System instructions
    :param channelType: Type of channel being requested (DM or Server)
    :return: API response from Gemini model
    """
    userID = str(ctx.author.id) if channelType == "Private DM" else str(ctx.user.id)

    if not USER_LLM_REQUEST_LOCK.get(f"{userID}Gemini", None):
        USER_LLM_REQUEST_LOCK[f"{userID}Gemini"] = asyncio.Lock()

    try:
        async with USER_LLM_REQUEST_LOCK[f"{userID}Gemini"]:
            if userInput.get("Image", None) is not None:
                b64Data, fileExt, ftype = userInput["Image"]
                fileAttachment = '1 Image File'
            elif userInput.get("PDF", None) is not None:
                b64Data, fileExt, ftype = userInput["PDF"]
                fileAttachment = '1 PDF File'
            elif userInput.get("Audio", None) is not None:
                b64Data, fileExt, ftype = userInput["Audio"]
                fileAttachment = '1 Audio File'
            else:
                b64Data, fileExt, ftype = '', '', ''
                fileAttachment = ''
            textPrompt = userInput.get("Text", '')

            try:
                if model not in ["gemini-3.5-transcribe", "gemini-3.8-flash-tts"]:
                    lastResponseID = SamsonConfig[userID]["Latest Gemini Conversation ID"][SamsonConfig[userID]["Samson Roleplay"]] or None
                    if fileAttachment:
                        fileData = await asyncio.to_thread(base64.b64decode, b64Data)
                        inputTokenCountRequestQuery = types.Content(role="user", parts=[types.Part.from_bytes(data=fileData, mime_type=fileExt), types.Part.from_text(text=f"{instructions}\n{textPrompt}")])
                    else:
                        inputTokenCountRequestQuery = f"{instructions}\n{textPrompt}"
                    totalInputToken = (await GEMINI_LLM.aio.models.count_tokens(model=model, contents=inputTokenCountRequestQuery)).total_tokens
                    if totalInputToken > LLM_MODEL_INFORMATION[model]["Maximum Input Tokens"] or totalInputToken > LLM_MODEL_INFORMATION[model]["TPM"]:
                        if totalInputToken > LLM_MODEL_INFORMATION[model]["Maximum Input Tokens"]:
                            return f"YOUR PROMPT TOTAL TOKENS -> {totalInputToken} TOKENS EXCEEDING THE MODEL {model} INPUT TOKEN LIMIT OF {LLM_MODEL_INFORMATION[model]["Maximum Input Tokens"]} TOKENS!"
                        else:
                            return f"YOUR PROMPT TOTAL TOKENS -> {totalInputToken} TOKENS EXCEEDING THE MODEL {model} TPM limit OF {LLM_MODEL_INFORMATION[model]["TPM"]} TOKENS!"
                    if fileAttachment:
                        requestQuery = [{"type": ftype, "data": b64Data, "mime_type": fileExt}, {"type": "text", "text": textPrompt}]
                    else:
                        requestQuery = [{"type": "text", "text": textPrompt}]
                    response = await GEMINI_LLM.aio.interactions.create(model=model, input=requestQuery, system_instruction=instructions, generation_config={"thinking_level": thinking, "thinking_summaries": "auto"}, previous_interaction_id=lastResponseID, tools=[{"type": "google_search"}], store=True)
                    async with ConfigLock:
                        SamsonConfig[userID]["Latest Gemini Conversation ID"][SamsonConfig[userID]["Samson Roleplay"]] = response.id
                elif model == "gemini-3.5-transcribe":
                    response = await GEMINI_LLM.aio.interactions.create(model=model, input=[{"type": ftype, "data": b64Data, "mime_type": fileExt}])

                else:
                    response = await GEMINI_LLM.aio.interactions.create(model=model, input=[{"type": "user_input", "content": [{"type": "text", "text": textPrompt, "annotations": [{"type": "speech_metadata", "style": instructions}]}]}], response_format={"type": "audio"}, generation_config={"speech_config": [{"voice": "Algenib"}]})

                totalCost = await calculateUsageCost(model, response)
                finalResponseToSend = ''
                logResponse = ''
                if model == "gemini-3.8-flash-tts":
                    AudiofileNameToSave = GENERATED_AUDIO_PATH + '_'.join(time.ctime(time.time()).replace(':','_').split()) + f"_{userID}.wav"
                    finalResponseToSend = f"{response.output_audio.data}::{AudiofileNameToSave}" or 'No audio data was generated!'
                    logResponse = f"Model provided an audio file saved at `{AudiofileNameToSave}`"
                else:
                    for step in response.steps:
                        if step.type == "thought":
                            logResponse += f"### Internal Thinking Summary\n\n---\n\n"
                            if step.summary:
                                for content_block in step.summary:
                                    if content_block.type == "text":
                                        logResponse += f"{content_block.text}"
                            logResponse += f"{'\n\n' if logResponse[-2:] != '\n\n' else ''}---\n\n"

                        if step.type == 'google_search_call':
                            async with ConfigLock:
                                SamsonConfig[str(Samson.application_id)]["Current Google Search Tool Call"] += len(step.arguments.queries)
                                # https://aistudio.google.com/docs/google-search
                                if SamsonConfig[str(Samson.application_id)]["Current Google Search Tool Call"] > 5000:
                                    totalCost += round(0.014 * len(step.arguments.queries), 5)
                            logResponse += (f"### Google Search Queries\n\n---\n\n"
                                            f"`{step.arguments.queries}`\n\n---\n\n")

                        sourceReference = 1
                        if step.type == "model_output":
                            logResponse += f"### Final Response To User\n\n---\n\n"
                            for content_block in step.content:
                                if content_block.type == "text":
                                    finalResponseToSend +=  content_block.text
                                    if content_block.annotations:
                                        finalResponseToSend += "\n\n### Citations"
                                        for annotation in content_block.annotations:
                                            if annotation.type == "url_citation":
                                                finalResponseToSend += f"\n\n[{sourceReference}]  [{annotation.title}]({annotation.url})"
                                                sourceReference += 1
                        logResponse += finalResponseToSend

                await LogLLMResponses(ctx, model, response.usage, totalCost, textPrompt, logResponse,  channelType, fileAttachment)
                async with ConfigLock:
                    SamsonConfig[userID]["Current LLM Usage"] += totalCost
                    SamsonConfig[str(Samson.application_id)]["Current LLM Usage"] += totalCost
                    async with aiofiles.open(CONFIG_FILE_PATH, "w") as file:
                        await file.write(json.dumps(SamsonConfig, indent=4))
                return finalResponseToSend
            except Exception as e:
                await LogLLMResponses(ctx, model, None, 0, textPrompt, str(e),  channelType, fileAttachment)
                return f"THERE WAS AN ERROR WHILE PROCESSING THIS COMMAND! PLEASE TRY THE COMMAND AGAIN!"
    finally:
        if USER_LLM_REQUEST_LOCK.get(f"{userID}Gemini", None):
            del USER_LLM_REQUEST_LOCK[f"{userID}Gemini"]


async def gpt_text_and_audio_only(ctx: Any, userInput: dict, instructions: str, useCase: str, channelType: Literal["Public Discord Server", "Private DM"], model: str) -> tuple[str, str]:
    """
    Description: REST API call to OpenAI model for audio and text prompt
    :param ctx: Discord context
    :param userInput: A dictionary of user input data
    :param instructions: System instructions
    :param useCase: What is the use case scenario?
    :param channelType: What channel type?
    :param model: What GPT audio model?
    :return: API response from OpenAI model in a tuple contains text and audio data
    """
    userID = str(ctx.author.id) if channelType == "Private DM" else str(ctx.user.id)

    if not USER_LLM_REQUEST_LOCK.get(f"{userID}OpenAI", None):
        USER_LLM_REQUEST_LOCK[f"{userID}OpenAI"] = asyncio.Lock()

    try:
        async with USER_LLM_REQUEST_LOCK[f"{userID}OpenAI"]:
            audioInputData = userInput.get("Audio Prompt", None)
            textPrompt = userInput.get("Text Prompt", None)
            if audioInputData:
                fileAttachment = "1 Audio File"
            else:
                fileAttachment = ""
            try:
                if useCase in ["Audio Input and Audio Response", "Audio Summarization", "Text-to-audio Narration"]:
                    if useCase in ["Audio Input and Audio Response", "Audio Summarization"]:
                        b64AudioData, audioExt = audioInputData
                        textPrompt = f"{'Please listen to the audio recording and provide ONLY a helpful audio response!' if textPrompt else textPrompt}"
                        userRequest = {"role": "user", "content": [{"type": "text", "text": textPrompt}, {"type": "input_audio", "input_audio": {"data": b64AudioData, "format": audioExt}}]}
                    else:
                        userRequest = {"role": "user", "content": [{"type": "text", "text": textPrompt}]}
                    response = await OPENAI_LLM.chat.completions.create(model=model, modalities=["text", "audio"], audio={"voice": "onyx", "format": "wav"}, messages=[{"role": "system", "content": instructions}, userRequest], store=True)
                    textResponse = "Audio transcription: " + f"{response.choices[0].message.content or 'EMPTY TRANSCRIPTION' or response.choices[0].message.audio.transcript}"
                    AudiofileNameToSave = GENERATED_AUDIO_PATH + '_'.join(time.ctime(time.time()).replace(':','_').split()) + f"_{userID}.wav"
                    textResponse += f"\nAudio is saved at `{AudiofileNameToSave}`"
                    audioResponse = f"{response.choices[0].message.audio.data}::{AudiofileNameToSave}" or "No audio data was generated!"
                else:
                    b64AudioData, audioExt = audioInputData
                    audioBytes = await asyncio.to_thread(base64.b64decode, b64AudioData)
                    response = await OPENAI_LLM.audio.transcriptions.create(model=model, file=(f"file.{audioExt}", audioBytes, f"audio/{'mpeg' if audioExt == 'mp3' else 'wav'}"))
                    textResponse = response.text
                    audioResponse = ''
                totalCost = await calculateUsageCost(model, response)
                await LogLLMResponses(ctx, model, response.usage, totalCost, textPrompt or '', textResponse,  channelType, fileAttachment)
                async with ConfigLock:
                    SamsonConfig[userID]["Current LLM Usage"] += totalCost
                    SamsonConfig[str(Samson.application_id)]["Current LLM Usage"] += totalCost
                    async with aiofiles.open(CONFIG_FILE_PATH, "w") as file:
                        await file.write(json.dumps(SamsonConfig, indent=4))
                return textResponse, audioResponse
            except Exception as e:
                await LogLLMResponses(ctx, model, None, 0, textPrompt or '', str(e),  channelType, fileAttachment)
                return str(e), ""
    finally:
        if USER_LLM_REQUEST_LOCK.get(f"{userID}OpenAI", None):
            del USER_LLM_REQUEST_LOCK[f"{userID}OpenAI"]


@tasks.loop(time=datetime.time(hour=0, minute=0, tzinfo=ZoneInfo("America/New_York")))  # A task every new day
async def update_user_command_limit_and_llm_usage():
    global previousDate, previousMonth, previousYear

    logMessage = (f"# {time.ctime(time.time())}\n\n---\n\n"
                  f"## Resetting User Daily Application Command Usage\n")
    try:
        print("Resetting user daily application command usage limit...")
        async with ConfigLock:
            for userId in SamsonConfig:
                if userId != str(Samson.application_id):
                    logMessage += f"- **{userId}:** Last Command Usage `{SamsonConfig[userId]["Current command usage limit"]}` -> New Command Usage `{COMMAND_USAGE}`\n"
                    SamsonConfig[userId]["Current command usage limit"] = COMMAND_USAGE
            async with aiofiles.open(CONFIG_FILE_PATH, "w") as file:
                await file.write(json.dumps(SamsonConfig, indent=4))
        print("Successfully resetting user daily application command usage limit!")
        await TaskLogging(logMessage + "\n---\n\n")
    except Exception as error:
        print(f"An error occurs while resetting user daily application command usage limit\n{error}")
        logMessage += (f"## CRITICAL ERROR\n"
                       f"**{error}**\n\n---\n\n")
        await TaskLogging(logMessage)

    if (datetime.datetime.now(ZoneInfo("America/New_York"))).weekday() == 0: # Every Monday morning
        logMessage = (f"# {time.ctime(time.time())}\n\n---\n\n"
                      f"## Resetting User Weekly LLM Usage\n")
        try:
            print("Resetting user weekly LLM usage...")
            async with ConfigLock:
                for userId in SamsonConfig:
                    if userId != str(Samson.application_id):
                        logMessage += f"- **{userId}:** Last Weekly LLM Usage `${SamsonConfig[userId]["Current LLM Usage"]}` -> New Weekly LLM Usage `$0`\n"
                        SamsonConfig[userId]["Current LLM Usage"] = 0
                async with aiofiles.open(CONFIG_FILE_PATH, "w") as file:
                    await file.write(json.dumps(SamsonConfig, indent=4))
            print("Successfully resetting user weekly LLM usage!")
            await TaskLogging(logMessage + "\n---\n\n")
        except Exception as error:
            print(f"An error occurs while resetting user weekly LLM usage!\n{error}")
            logMessage += (f"## CRITICAL ERROR\n"
                           f"**{error}**\n\n---\n\n")
            await TaskLogging(logMessage)

    currentTime = time.ctime(time.time()).split()

    # Checking new date
    if currentTime[2] != previousDate:
        print(f"New Day of the Month Change: {previousMonth} {previousDate} -> {currentTime[1]} {currentTime[2]}")
        logMessage = (f"# {time.ctime(time.time())}\n\n---\n\n"
                          f"## Updating LLMMonthlyUsageReport.png\n")
        try:
            print(f"Updating LLMMonthlyUsageReport.png...")
            async with MonthlyCSVLock:
                monthlyData = await asyncio.to_thread(pd.read_csv, f"{LLM_USAGE_LOG_DIR}LLMMonthlyUsage.csv")
            monthlyTotalInputToken = []
            monthlyTotalOutputToken = []
            monthlyTotalCost = []
            for day in range(1, int(previousDate) + 1):
                dailyTotalInputToken = 0
                dailyTotalOutputToken = 0
                dailyTotalCost = 0
                for _, row in monthlyData.iterrows():
                    if int(row["Date"].split(" ")[1]) == day:
                        dailyTotalInputToken += row["Total Input Tokens"]
                        dailyTotalOutputToken += row["Total Output Tokens"]
                        dailyTotalCost += row["Total Cost"]
                monthlyTotalInputToken.append(dailyTotalInputToken)
                monthlyTotalOutputToken.append(dailyTotalOutputToken)
                monthlyTotalCost.append(round(dailyTotalCost, 5))
            datasets = [
                {"values": monthlyTotalInputToken, "title": "Total Input Tokens", "color": "Blue"},
                {"values": monthlyTotalOutputToken, "title": "Total Output Tokens", "color": "Green"},
                {"values": monthlyTotalCost, "title": "Total Cost ($)", "color": "Orange"},
            ]
            dates = [str(date) for date in range(1, int(previousDate) + 1)]
            plotBarCharts(datasets, dates, "LLM Usage - Monthly Overview", f"{LLM_USAGE_LOG_DIR}{previousYear}/{previousMonth}/LLMMonthlyUsageReport.png")
            print(f"Successfully Updating LLMMonthlyUsageReport.png!")
            logMessage += (f"- **Update Success**\n"
                           f"## Updating LLMModelsUsed.png\n")

            try:
                print(f"Updating LLMModelsUsed.png...")
                LLMModels = []
                LLMModelUses = []
                for _, row in monthlyData.iterrows():
                    if row["LLM Models"] not in LLMModels:
                        LLMModels.append(row["LLM Models"])
                        LLMModelUses.append(1)
                    else:
                        LLMModelUses[LLMModels.index(row["LLM Models"])] += 1
                plotModelCalls(LLMModels, LLMModelUses, f"{LLM_USAGE_LOG_DIR}{previousYear}/{previousMonth}/LLMModelsUsed.png")
                print(f"Successfully Updating LLMModelsUsed.png!")
                logMessage += f"- **Update Success**\n\n---\n\n"
                await TaskLogging(logMessage)

            except Exception as error:
                print(f"An error occurs while updating LLMModelsUsed.png\n{error}")
                logMessage += (f"## CRITICAL ERROR\n"
                               f"**{error}**\n\n---\n\n")
                await TaskLogging(logMessage)

        except Exception as error:
            print(f"An error occurs while updating LLMMonthlyUsageReport.png\n{error}")
            logMessage += (f"## CRITICAL ERROR\n"
                               f"**{error}**\n\n---\n\n")
            await TaskLogging(logMessage)

        previousDate = currentTime[2]


    # Checking new year
    if currentTime[4] != previousYear:
        print(f"New Year Change: {previousYear} -> {currentTime[4]}")
        logMessage = (f"# {time.ctime(time.time())}\n\n---\n\n"
                        f"## Generating LLM Usage Yearly Report\n")
        try:
            print(f"Generating LLM Usage Yearly Report...")
            async with YearlyCSVLock:
                yearlyData = await asyncio.to_thread(pd.read_csv, f"{LLM_USAGE_LOG_DIR}LLMYearlyUsage.csv")
            months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            monthlyTotalInputTokens = []
            monthlyTotalOutputTokens = []
            monthlyTotalCosts = []
            for month in months:
                monthlyTotalInputToken = 0
                monthlyTotalOutputToken = 0
                monthlyTotalCost = 0
                for _, row in yearlyData.iterrows():
                    if row["Date"].split(' ')[0] == month:
                        monthlyTotalInputToken += row["Total Input Tokens"]
                        monthlyTotalOutputToken += row["Total Output Tokens"]
                        monthlyTotalCost += row["Total Cost"]
                monthlyTotalInputTokens.append(monthlyTotalInputToken)
                monthlyTotalOutputTokens.append(monthlyTotalOutputToken)
                monthlyTotalCosts.append(round(monthlyTotalCost, 5))
            datasets = [
                {"values": monthlyTotalInputTokens, "title": "Total Input Tokens", "color": "Blue"},
                {"values": monthlyTotalOutputTokens, "title": "Total Output Tokens", "color": "Green"},
                {"values": monthlyTotalCosts, "title": "Total Cost ($)", "color": "Orange"},
            ]
            plotBarCharts(datasets, months, "LLM Usage - End of Year Overview",f"{LLM_USAGE_LOG_DIR}{previousYear}/FullYearUsageReport.png")
            print(f"Successfully Generating LLM Usage Yearly Report!")
            logMessage += (f"- **End Of Year LLM Usage Report Saved At `{LLM_USAGE_LOG_DIR}{previousYear}/FullYearUsageReport.png`**\n"
                           f"## Resetting LLMYearlyUsage.csv\n")

            try:
                print(f"Resetting LLMYearlyUsage.csv...")
                await writingLLMUsageCsv(f"{LLM_USAGE_LOG_DIR}LLMYearlyUsage.csv", "w", ["Date", "Total Input Tokens", "Total Output Tokens", "LLM Models", "Total Cost"], YearlyCSVLock)
                print(f"Successfully resetting LLMYearlyUsage.csv!")
                logMessage += (f"- **Resetting LLMYearlyUsage.csv Done!**\n"
                               f"## Creating A New Year Folder\n")

                try:
                    print(f"Creating a new year folder...")
                    os.mkdir(f"{LLM_USAGE_LOG_DIR}{currentTime[4]}")
                    print(f"Successfully create a new year folder!")
                    logMessage += f"- **Creating a new year folder at `{LLM_USAGE_LOG_DIR}{currentTime[4]}`**\n\n---\n\n"
                    await TaskLogging(logMessage)

                except Exception as error:
                    print(f"An error occurs while creating a new year folder\n{error}")
                    logMessage += (f"## CRITICAL ERROR\n"
                               f"**{error}**\n\n---\n\n")
                    await TaskLogging(logMessage)

            except Exception as error:
                print(f"An error occurs while resetting LLMYearlyUsage.csv\n{error}")
                logMessage += (f"## CRITICAL ERROR\n"
                               f"**{error}**\n\n---\n\n")
                await TaskLogging(logMessage)

        except Exception as error:
            print(f"An error occurs while generating LLM Usage Yearly Report\n{error}")
            logMessage += (f"## CRITICAL ERROR\n"
                           f"**{error}**\n\n---\n\n")
            await TaskLogging(logMessage)

        previousYear = currentTime[4]


    # Checking new month
    if currentTime[1] != previousMonth:
        print(f"New Month Change: {previousMonth} -> {currentTime[1]}")

        logMessage = (f"# {time.ctime(time.time())}\n\n---\n\n"
                      f"## Resetting Samson Monthly LLM usage\n")
        try:
            print("Resetting Samson Monthly LLM usage...")
            async with ConfigLock:
                logMessage += f"**Samson Previous Monthly LLM Usage `${SamsonConfig[str(Samson.application_id)]["Current LLM Usage"]}` -> $0\n\n---\n\n"
                SamsonConfig[str(Samson.application_id)]["Current LLM Usage"] = 0
                SamsonConfig[str(Samson.application_id)]["Current Google Search Tool Call"] = 0
                async with aiofiles.open(CONFIG_FILE_PATH, "w") as file:
                    await file.write(json.dumps(SamsonConfig, indent=4))
            print("Successfully resetting Samson Monthly LLM usage!")
            await TaskLogging(logMessage)
        except Exception as error:
            print(f"An error occurs while resetting Samson Monthly LLM usage!\n{error}")
            logMessage += (f"## CRITICAL ERROR\n"
                           f"**{error}**\n\n---\n\n")

        logMessage = (f"# {time.ctime(time.time())}\n\n---\n\n"
                      f"## Resetting LLMMonthlyUsage.csv\n")
        try:
            print(f"Resetting LLMMonthlyUsage.csv...")
            await writingLLMUsageCsv(f"{LLM_USAGE_LOG_DIR}LLMMonthlyUsage.csv", "w", ["Date", "Total Input Tokens", "Total Output Tokens", "LLM Models", "Total Cost"], MonthlyCSVLock)
            print(f"Successfully resetting LLMMonthlyUsage.csv!")
            logMessage += (f"**Resetting LLMMonthlyUsage.csv Done!**\n"
                           f"## Creating A New Month Folder\n")

            try:
                print(f"Creating a new month folder...")
                os.mkdir(f"{LLM_USAGE_LOG_DIR}{currentTime[4]}/{currentTime[1]}")
                print(f"Successfully create a new month folder!")
                logMessage += f"- **Creating a new month folder at `{LLM_USAGE_LOG_DIR}{currentTime[4]}/{currentTime[1]}`**\n\n---\n\n"
                await TaskLogging(logMessage)

            except Exception as error:
                print(f"An error occurs while creating a new month folder\n{error}")
                logMessage += (f"## CRITICAL ERROR\n"
                               f"**{error}**\n\n---\n\n")

        except Exception as error:
            print(f"An error occurs while resetting LLMMonthlyUsage.csv\n{error}")
            logMessage += (f"## CRITICAL ERROR\n"
                           f"**{error}**\n\n---\n\n")
        previousMonth = currentTime[1]


# Command for Bot Owner ONLY!
@Samson.tree.command(
    name="command_usage",
    description="Adding or reducing command usage value to a mentioned user in the server. Bot Owner Only Command!!!"
)
@app_commands.describe(user="Mention a user in the server, e.g., @user123", action="ADD or REDUCE", value="How many command usage value to be added or removed?")
@app_commands.guild_only
async def command_usage(ctx, user: discord.User, action: Literal["ADD", "REDUCE"], value: int):
    await ctx.response.defer(ephemeral=True)
    if ctx.user.id == OWNER_DISCORD_USER_ID:
        if user.id != Samson.application_id:
            currentCommandUsage = SamsonConfig[str(user.id)]["Current command usage limit"]
            async with ConfigLock:
                if action == "ADD":
                    SamsonConfig[str(user.id)]["Current command usage limit"] += value
                elif action == "REDUCE":
                    SamsonConfig[str(user.id)]["Current command usage limit"] -= value
                async with aiofiles.open(CONFIG_FILE_PATH, "w") as file:
                    await file.write(json.dumps(SamsonConfig, indent=4))
            await DiscordApplicationCommandLog(ctx, "/command_usage", f"Approved/{user.name} {'gained additional' if action == 'ADD' else 'lost'} {value} from current daily command usage of {currentCommandUsage}")
            await ctx.followup.send(f"Command Successfully Executed!\n**{user.name} current command usage value:** `{SamsonConfig[str(user.id)]["Current command usage limit"]}`")
        else:
            await DiscordApplicationCommandLog(ctx, "/command_usage", f"Denied/This command does not applied to Samson itself!")
            await ctx.followup.send(f"This command does not applied to Samson itself!")
    else:
        await DiscordApplicationCommandLog(ctx, "/command_usage", f"Denied/{ctx.user.name} is not Samson owner!")
        await ctx.followup.send("This command can only be used by the owner of this bot!")


# Command for Bot Owner ONLY!
@Samson.tree.command(name="get_user_list_of_permissions", description="Get the permissions granted to a mentioned user in the server. Bot Owner Only Command!!!")
@app_commands.describe(member="Mention a user in the server, e.g., @user123")
@app_commands.guild_only
async def get_user_list_of_permissions(ctx, member: discord.User):
    await ctx.response.defer(ephemeral=True)
    if ctx.user.id == OWNER_DISCORD_USER_ID:
        try:
            memberPermissions = member.guild_permissions
            permissionList = []
            for permission, status in iter(memberPermissions):
                permissionList.append(f"- **{permission.replace("_", " ").upper()}:** `{status}`")
            await DiscordApplicationCommandLog(ctx, "/get_user_list_of_permissions", f"Approved/User {member.name} permission list within the server was sent!")
            await ctx.followup.send(f"# Permissions for '{member.name}' from Server '{ctx.channel.guild.name}'\n" + "\n".join(permissionList))
        except Exception as error:
            await DiscordApplicationCommandLog(ctx, "/get_user_list_of_permissions", f"Denied/Error {error}")
            await ctx.followup.send(f"Error Retrieving Permissions for '{member.name}' from Server '{ctx.channel.guild.name}':\n{error}")
    else:
        await DiscordApplicationCommandLog(ctx, "/get_user_list_of_permissions", f"Denied/{ctx.user.name} is not Samson owner!")
        await ctx.followup.send("This command can only be used by the owner of this bot!")


# Command for Bot Owner ONLY!
@Samson.tree.command(name="application_command_config", description="Permanently Ban or Unban a member from the server to use certain application command!")
@app_commands.describe(
    action="Ban or unban a member from the server to use certain application command",
    member="Mention a user in the server, e.g., @user123",
    application_command="What application command from the list to be banned?"
)
async def application_command_config(ctx, action: Literal["BAN", "UNBAN"], member: discord.User, application_command: Literal["/clear_last_message", "/clear_all_message", "/clear_user_message",  "/direct_message", "/openai_gpt_chat", "/google_gemini_chat", "/openai_gpt_audio", "/google_gemini_audio", "/roleplay"]):
    await ctx.response.defer(ephemeral=True)
    if ctx.user.id == OWNER_DISCORD_USER_ID:
        if member.id != Samson.application_id:
            async with ConfigLock:
                if action == "BAN":
                    if application_command in SamsonConfig[str(member.id)]["Banned Application Commands"]:
                        await ctx.followup.send(f"User {member.name} has already been permanently banned from using {application_command}!")
                    else:
                        SamsonConfig[str(member.id)]["Banned Application Commands"].append(application_command)
                        await ctx.followup.send(f"User {member.name} is permanently banned from using {application_command}!")
                        try:
                            await member.send(f"You have been banned from using {application_command} by my owner!")
                        except Exception:
                            pass
                else:
                    if application_command not in SamsonConfig[str(member.id)]["Banned Application Commands"]:
                        await ctx.followup.send(f"User {member.name} has already been unbanned and allowed to use {application_command}!")
                    else:
                        SamsonConfig[str(member.id)]["Banned Application Commands"].remove(application_command)
                        await ctx.followup.send(f"User {member.name} is unbanned and allowed to use {application_command}!")
                        try:
                            await member.send(f"You have been unbanned from using {application_command} by my owner!")
                        except Exception:
                            pass
                async with aiofiles.open(CONFIG_FILE_PATH, "w") as file:
                    await file.write(json.dumps(SamsonConfig, indent=4))
                await DiscordApplicationCommandLog(ctx, "/application_command_config", f"Approved/Samson Command '{application_command}' is {action} for User {member.name} - ID {member.id}!")
        else:
            await DiscordApplicationCommandLog(ctx, "/application_command_config", f"Denied/This command does not applied to Samson itself!")
            await ctx.followup.send(f"This command does not applied to Samson itself!")
    else:
        await DiscordApplicationCommandLog(ctx, "/application_command_config", f"Denied/{ctx.user.name} is not Samson owner!")
        await ctx.followup.send("This command can only be used by the owner of this bot!")


# Command for Bot Owner ONLY!
@Samson.tree.command(name="view_user_ban_command_status", description="Viewing Samson's users application command ban status")
@app_commands.guild_only
async def view_user_ban_command_status(ctx):
    await ctx.response.defer(ephemeral=True)
    if ctx.user.id == OWNER_DISCORD_USER_ID:
        async with ConfigLock:
            report = ""
            for member in ctx.guild.members:
                if member.id not in [Samson.application_id, OWNER_DISCORD_USER_ID]:
                    report += f"User **{member.name}** -ID **{member.id}** is permanently banned from using the following application commands:\n"
                    BannedApplicationCommands = SamsonConfig[str(member.id)]["Banned Application Commands"]
                    if BannedApplicationCommands:
                        for applicationCommand in BannedApplicationCommands:
                            report += f"`{applicationCommand}`\n"
                    else:
                        report += "No banned application commands!\n"
                    report += "\n\n"
            if len(report) > 1500:
                replyFile = discord.File(fp=BytesIO(report.encode('utf-8')), filename="applicationCommandBanStatus.md")
                await ctx.followup.send("", file=replyFile)
            else:
                await ctx.followup.send(report)
            async with aiofiles.open(CONFIG_FILE_PATH, "w") as file:
                await file.write(json.dumps(SamsonConfig, indent=4))
            await DiscordApplicationCommandLog(ctx, "/view_user_ban_command_status", f"Approved/Application Command Banned List For All Users Within The Server Was Displayed!")
    else:
        await DiscordApplicationCommandLog(ctx, "/view_user_ban_command_status", f"Denied/{ctx.user.name} is not Samson owner!")
        await ctx.followup.send("This command can only be used by the owner of this bot!")


@Samson.tree.command(name="view_samson_config", description="Viewing your current personal configuration for Samson")
async def view_samson_config(ctx):
    await ctx.response.defer(ephemeral=True)
    await ctx.followup.send(
            f"# Your Personal LLM Configuration For Samson\n"
            f"- **Preferred LLM Provider:** `{SamsonConfig[str(ctx.user.id)]["Preferred LLM Provider"]}`\n"
            f"- **Your Current Weekly LLM Usage Limit:** `${SamsonConfig[str(ctx.user.id)]["Current LLM Usage"]}/${WEEKLY_LLM_USAGE_LIMIT}`\n"
            f"- **Your Preferred OpenAI Model:** `{SamsonConfig[str(ctx.user.id)]["OpenAI Model"]}`\n"
            f"- **Your Preferred OpenAI Model Reasoning Effort:** `{SamsonConfig[str(ctx.user.id)]["OpenAI Reasoning Effort"]}`\n"
            f"- **Your Preferred Gemini Model:** `{SamsonConfig[str(ctx.user.id)]["Gemini Model"]}`\n"
            f"- **Your Preferred Gemini Model Thinking Effort:** `{SamsonConfig[str(ctx.user.id)]["Gemini Reasoning Effort"]}`\n"
            f"# Your Current Banned Application Command\n"
            f"```{'None' if not SamsonConfig[str(ctx.user.id)]["Banned Application Commands"] else '\n'.join(SamsonConfig[str(ctx.user.id)]["Banned Application Commands"])}```")
    await DiscordApplicationCommandLog(ctx, "/view_samson_config", f"Approved/Samson Configuration For User {ctx.user.name} - ID {ctx.user.id} was shown!")


@Samson.tree.command(name="samson_llm_config", description="Modifying your current personal LLM configuration for Samson")
@app_commands.describe(
    llm_provider="Please select an LLM provider you prefer!",
    openai_model="Please select an OpenAI chat model you prefer!",
    openai_reasoning_effort="Please select the following OpenAI reasoning effort!",
    gemini_model="Please select a Gemini multi-model model you prefer!",
    gemini_thinking_level="Please select the following Gemini thinking level!",
)
async def samson_llm_config(ctx, llm_provider: Literal["OpenAI", "Google Gemini"], openai_model: Literal["gpt-6.2-astra", "gpt-6.2-sol", "gpt-6-astra", "gpt-6.1-sol", "gpt-6.1-terra", "gpt-6-luna", "gpt-6-sol", "gpt-5.6-sol", "gpt-5.6-terra", "gpt-5.6-luna", "gpt-5.5", "gpt-5.4", "gpt-5.2"], openai_reasoning_effort: Literal["none", "low", "medium", "high", "xhigh", "max"], gemini_model: Literal["gemini-4-argon", "gemini-4-hydrogen", "gemini-4-neo", "gemini-4-carbon", "gemini-3.8-flash", "gemini-3.6-flash"], gemini_thinking_level: Literal["minimal", "low", "medium", "high", "xhigh"]):
    await ctx.response.defer(ephemeral=True)
    if openai_reasoning_effort in LLM_MODEL_INFORMATION[openai_model]["Reasoning"]:
        if gemini_thinking_level in LLM_MODEL_INFORMATION[gemini_model]["Reasoning"]:
            async with ConfigLock:
                SamsonConfig[str(ctx.user.id)]["Preferred LLM Provider"] = llm_provider
                SamsonConfig[str(ctx.user.id)]["OpenAI Model"] = openai_model
                SamsonConfig[str(ctx.user.id)]["OpenAI Reasoning Effort"] = openai_reasoning_effort
                SamsonConfig[str(ctx.user.id)]["Gemini Model"] = gemini_model
                SamsonConfig[str(ctx.user.id)]["Gemini Reasoning Effort"] = gemini_thinking_level
                async with aiofiles.open(CONFIG_FILE_PATH, "w") as file:
                    await file.write(json.dumps(SamsonConfig, indent=4))
                await ctx.followup.send(f"# YOUR PERSONAL LLM CONFIGURATION FOR SAMSON HAS BEEN UPDATED WITH THE FOLLOWING OPTIONS:\n"
                                        f"- **Your Preferred LLM Provider:** `{llm_provider}`\n"
                                        f"- **Your Preferred OpenAI Chat Model:** `{openai_model}`\n"
                                        f"- **The Reasoning Effort For {openai_model}:** `{openai_reasoning_effort}`\n"
                                        f"- **Your Preferred Gemini Multi-Modal Model:** `{gemini_model}`\n"
                                        f"- **The Thinking Level For {gemini_model}:** `{gemini_thinking_level}`\n"
                                        f"# IMPORTANT NOTE\n"
                                        f"- Whenever you chat with Samson via direct message or mentioned in a public server, Samson will use the LLM model `{openai_model if llm_provider == 'OpenAI' else gemini_model}` from your preferred LLM provider `{llm_provider}`")
                await DiscordApplicationCommandLog(ctx, "/samson_llm_config", f"Approved/User {ctx.user.name} - ID {ctx.user.id} modified Samson Configuration with options Preferred LLM Provider -> {llm_provider}, Preferred OpenAI Model -> {openai_model} with reasoning effort {openai_reasoning_effort}, Preferred Gemini Model -> {gemini_model} with thinking level {gemini_thinking_level}")
        else:
            await ctx.followup.send(f"Error configuring thinking level `{gemini_model}` for Gemini model `{gemini_model}`\n"
                                    f"The acceptable thinking level options are:\n"
                                    f"`{LLM_MODEL_INFORMATION[gemini_model]["Reasoning"]}`")
            await DiscordApplicationCommandLog(ctx, "/samson_llm_config", f"Denied/User {ctx.user.name} - ID {ctx.user.id} modified Samson Configuration with invalid Gemini thinking level '{gemini_thinking_level}' for Gemini model '{gemini_model}'")
    else:
        await ctx.followup.send(f"Error configuring reasoning effort `{openai_reasoning_effort}` for OpenAI model `{openai_model}`\n"
                                 f"The acceptable reasoning effort options are:\n"
                                 f"`{LLM_MODEL_INFORMATION[openai_model]["Reasoning"]}`")
        await DiscordApplicationCommandLog(ctx, "/samson_llm_config", f"Denied/User {ctx.user.name} - ID {ctx.user.id} modified Samson Configuration with invalid OpenAI reasoning effort '{openai_reasoning_effort}' for OpenAI model '{openai_model}'")


@Samson.tree.command(name="samson", description="Get Information about Knight Samson.")
async def samson(ctx):
    await ctx.response.defer(ephemeral=True)
    await ctx.followup.send(
        "I am a knight designed by Sir David Nguyen with ChatGPT and Google Gemini REST API integration to interact with user through Direct "
        "Message or in a Server. I have certain application commands that user can invoke, if and only if permitted by my owner! All commands can "
        f"only be invoked {COMMAND_USAGE} times daily!\n"
        "Command List:\n"
        "/samson\n"
        "/roleplay\n"
        "/openai_gpt_chat\n"
        "/google_gemini_chat\n"
        "/openai_gpt_audio\n"
        "/google_gemini_audio\n"
        "/clear_last_message\n"
        "/clear_all_message\n"
        "/clear_user_message\n"
        "/direct_message\n"
        "/clear_samson_dm_messages\n"
        "/view_samson_config\n"
        "/samson_llm_config")
    await DiscordApplicationCommandLog(ctx, "/samson", "Approved/Samson information was displayed to user!")


@Samson.tree.command(name="roleplay", description="Configuring Knight Samson to roleplay a specific personality")
@app_commands.describe(role="Select a role for Samson to role play")
async def roleplay(ctx, role: Literal["Medieval", "Futuristic", "Romantic", "Modern Day", "Military", "Horror", "Fitness Coach", "Viking", "Samurai", "Comedian", "Pirate", "Magician", "Caveman"]):
    await ctx.response.defer(ephemeral=True)
    if "/roleplay" not in SamsonConfig[str(ctx.user.id)]["Banned Application Commands"]:
        if SamsonConfig[str(ctx.user.id)]["Samson Roleplay"] == role:
            await ctx.followup.send(f"I'm already configured to role play as {role}")
            await DiscordApplicationCommandLog(ctx, "/roleplay", f"Denied/Samson already configured to roleplay as {role} for user!")
        else:
            async with ConfigLock:
                SamsonConfig[str(ctx.user.id)]["Samson Roleplay"] = role
                async with aiofiles.open(CONFIG_FILE_PATH, "w") as file:
                    await file.write(json.dumps(SamsonConfig, indent=4))
            if SamsonConfig[str(ctx.user.id)]["Preferred LLM Provider"] == "OpenAI":
                reply = await gpt_text_and_picture_inputs_only(ctx, "Introduce yourself", SamsonConfig[str(ctx.user.id)]["OpenAI Model"], SamsonConfig[str(ctx.user.id)]["OpenAI Reasoning Effort"], INSTRUCTION_LISTS[role], [], "Public Discord Server")
            else:
                reply = await gemini_text_and_picture_and_audio_only(ctx, {"Text": "Introduce yourself"}, SamsonConfig[str(ctx.user.id)]["Gemini Model"], SamsonConfig[str(ctx.user.id)]["Gemini Reasoning Effort"], INSTRUCTION_LISTS[role], "Public Discord Server")
            await ctx.followup.send(reply)
            await DiscordApplicationCommandLog(ctx, "/roleplay", f"Approved/Samson is configured to roleplay as {role} for user {ctx.user.name} - ID {ctx.user.id}")
    else:
        await ctx.response.defer(ephemeral=True)
        await ctx.followup.send("You are banned from using this application command by my owner!")
        await DiscordApplicationCommandLog(ctx, "/roleplay", f"Denied/User is banned from using the command!")


@Samson.tree.command(name="openai_gpt_chat", description="Interacting with OpenAI GPT chat models")
@app_commands.describe(message="Input your prompt",
                       keep_secret="Select Yes if you want the output only visible between you and me!",
                       file_attachment="(OPTIONAL) Please Upload only PNG, JPG, or PDF files!")
@app_commands.guild_only
async def openai_gpt_chat(ctx, message: str, keep_secret: Literal["Yes", "No"], file_attachment: discord.Attachment | None):
    if "/openai_gpt_chat" not in SamsonConfig[str(ctx.user.id)]["Banned Application Commands"]:
        if SamsonConfig[str(Samson.application_id)]["Current LLM Usage"] < OVERALL_LLM_USAGE_LIMIT:
            if SamsonConfig[str(ctx.user.id)]["Current LLM Usage"] < WEEKLY_LLM_USAGE_LIMIT:
                if await CheckingUserCurrentCommandUsage(ctx.user.id):
                    instruction = INSTRUCTION_LISTS[SamsonConfig[str(ctx.user.id)]["Samson Roleplay"]]
                    if keep_secret == "Yes":
                        await ctx.response.defer(ephemeral=True)
                    else:
                        await ctx.response.defer()
                    if file_attachment is not None:
                        fileContent = await file_attachment.read()
                        if len(fileContent) > 50000000:
                            await ctx.followup.send("Your file size exceed 50 MB! OpenAI API can only accepted file below 50 MB for every request!")
                            await DiscordApplicationCommandLog(ctx, "/openai_gpt_chat", "Denied/User uploaded file size exceed 50 MB!")
                            return
                        mime = magic.from_buffer(fileContent, mime=True)
                        fileExt = mimetypes.guess_extension(mime) or ''
                        if not fileExt.endswith((".png", ".jpg", ".jpeg", ".pdf")):
                            await ctx.followup.send("Please upload your file attachments in PNG, JPG, or PDF format!")
                            await DiscordApplicationCommandLog(ctx, "/openai_gpt_chat", "Denied/User uploaded unaccepted file format!")
                            return
                        base64Content = (await asyncio.to_thread(base64.b64encode, fileContent)).decode("utf-8")
                        if fileExt.endswith(".pdf"):
                            fileContent = [base64Content, "PDF"]
                        else:
                            fileContent = [base64Content, "IMAGE"]
                        reply = await gpt_text_and_picture_inputs_only(ctx, message, SamsonConfig[str(ctx.user.id)]["OpenAI Model"], SamsonConfig[str(ctx.user.id)]["OpenAI Reasoning Effort"], instruction, fileContent, "Public Discord Server")
                    else:
                        reply = await gpt_text_and_picture_inputs_only(ctx, message, SamsonConfig[str(ctx.user.id)]["OpenAI Model"], SamsonConfig[str(ctx.user.id)]["OpenAI Reasoning Effort"], instruction, [], "Public Discord Server")
                    if len(reply) > 1500:
                        replyFile = discord.File(fp=BytesIO(reply.encode('utf-8')), filename="reply.md")
                        await ctx.followup.send("", file=replyFile)
                    else:
                        await ctx.followup.send(reply)
                    await DiscordApplicationCommandLog(ctx, "/openai_gpt_chat", f"Approved/OpenAI model {SamsonConfig[str(ctx.user.id)]["OpenAI Model"]} successfully responded to user prompt!")
                else:
                    await ctx.response.defer(ephemeral=True)
                    await ctx.followup.send(f"You have reached the daily maximum command usage!")
                    await DiscordApplicationCommandLog(ctx, "/openai_gpt_chat", f"Denied/User has reached their daily command usage limit!")
            else:
                await ctx.response.defer(ephemeral=True)
                await ctx.followup.send("You have used up your weekly Samson LLM usage! Please wait for the value to reset on the first day of next week!")
                await DiscordApplicationCommandLog(ctx, "/openai_gpt_chat", f"Denied/User has reached their weekly LLM usage limit!")
        else:
            await ctx.response.defer(ephemeral=True)
            await ctx.followup.send("Samson LLM API usage has reached it limit! Please wait for the value to reset on the first day of next month!")
            await DiscordApplicationCommandLog(ctx, "/openai_gpt_chat", f"Denied/Samson has reached the monthly LLM usage limit!")
    else:
        await ctx.response.defer(ephemeral=True)
        await ctx.followup.send("You are banned from using this application command by my owner!")
        await DiscordApplicationCommandLog(ctx, "/openai_gpt_chat", f"Denied/User is banned from using the command!")


@Samson.tree.command(name="google_gemini_chat", description="Interacting with Google Gemini chat models")
@app_commands.describe(message="Input your prompt",
                       keep_secret="Select Yes if you want the output only visible between you and me!",
                       file_attachment="(OPTIONAL) Please Upload only PNG, JPG, or PDF files!"
)
@app_commands.guild_only
async def google_gemini_chat(ctx, message: str,keep_secret: Literal["Yes", "No"], file_attachment: discord.Attachment | None):
    if "/google_gemini_chat" not in SamsonConfig[str(ctx.user.id)]["Banned Application Commands"]:
        if SamsonConfig[str(Samson.application_id)]["Current LLM Usage"] < OVERALL_LLM_USAGE_LIMIT:
            if SamsonConfig[str(ctx.user.id)]["Current LLM Usage"] < WEEKLY_LLM_USAGE_LIMIT:
                if await CheckingUserCurrentCommandUsage(ctx.user.id):
                    instruction = INSTRUCTION_LISTS[SamsonConfig[str(ctx.user.id)]["Samson Roleplay"]]
                    if keep_secret == "Yes":
                        await ctx.response.defer(ephemeral=True)
                    else:
                        await ctx.response.defer()
                    if file_attachment is not None:
                        fileContent = await file_attachment.read()
                        mime = magic.from_buffer(fileContent, mime=True)
                        fileExt = mimetypes.guess_extension(mime)
                        if not fileExt.endswith((".png", ".jpg", ".jpeg", ".pdf")):
                            await ctx.followup.send("Please upload your file attachments in PNG, JPG, or PDF format!")
                            await DiscordApplicationCommandLog(ctx, "/google_gemini_chat", "Denied/User uploaded unaccepted file format!")
                            return
                        base64Content = (await asyncio.to_thread(base64.b64encode, fileContent)).decode("utf-8")
                        if fileExt in [".png", ".jpg", ".jpeg"]:
                            if len(fileContent) > 100000000:
                                await ctx.followup.send("Your image file size exceed 100 MB! Gemini API can only accepted image file below 100 MB for every request!")
                                await DiscordApplicationCommandLog(ctx, "/google_gemini_chat", "Denied/User uploaded image file size exceed 100 MB!")
                                return
                            userInput = {"IMAGE": [base64Content, f"image/{fileExt.replace('.', '')}", "image"], "Text": message}
                        else:
                            if len(fileContent) > 50000000:
                                await ctx.followup.send("Your PDF file size exceed 50 MB! Gemini API can only accepted PDF file below 50 MB for every request!")
                                await DiscordApplicationCommandLog(ctx, "/google_gemini_chat", "Denied/User uploaded PDF file size exceed 50 MB!")
                                return
                            userInput = {"IMAGE": [base64Content, f"application/pdf", "document"], "Text": message}
                    else:
                        userInput = {"Text": message}
                    reply = await gemini_text_and_picture_and_audio_only(ctx, userInput, SamsonConfig[str(ctx.user.id)]["Gemini Model"], SamsonConfig[str(ctx.user.id)]["Gemini Reasoning Effort"], instruction, "Public Discord Server")
                    if len(reply) > 1500:
                        replyFile = discord.File(fp=BytesIO(reply.encode('utf-8')), filename="reply.md")
                        await ctx.followup.send("", file=replyFile)
                    else:
                        await ctx.followup.send(reply)
                    await DiscordApplicationCommandLog(ctx, "/google_gemini_chat", f"Approved/Gemini model {SamsonConfig[str(ctx.user.id)]["Gemini Model"]} successfully responded to user prompt!")
                else:
                    await ctx.response.defer(ephemeral=True)
                    await ctx.followup.send(f"You have reached the daily maximum command usage!")
                    await DiscordApplicationCommandLog(ctx, "/google_gemini_chat", f"Denied/User has reached their daily command usage limit!")
            else:
                await ctx.response.defer(ephemeral=True)
                await ctx.followup.send("You have used up your weekly Samson LLM usage! Please wait for the value to reset on the first day of next week!")
                await DiscordApplicationCommandLog(ctx, "/google_gemini_chat", f"Denied/User has reached their weekly LLM usage limit!")
        else:
            await ctx.response.defer(ephemeral=True)
            await ctx.followup.send("Samson LLM API usage has reached it limit! Please wait for the value to reset on the first day of next month!")
            await DiscordApplicationCommandLog(ctx, "/google_gemini_chat", f"Denied/Samson has reached the monthly LLM usage limit!")
    else:
        await ctx.response.defer(ephemeral=True)
        await ctx.followup.send("You are banned from using this application command by my owner!")
        await DiscordApplicationCommandLog(ctx, "/google_gemini_chat", f"Denied/User is banned from using the command!")


@Samson.tree.command(name="openai_gpt_audio", description="Interacting with OpenAI GPT audio model")
@app_commands.describe(
    keep_secret="Select Yes if you want the output only visible between you and me!",
    use_cases="Please select the following options",
    message="(OPTIONAL) Input your prompt",
    file_attachment="(OPTIONAL) Please Upload Only audio with .wav or .mp3 formats",
)
async def openai_gpt_audio(ctx, keep_secret: Literal["Yes", "No"], use_cases: Literal["Audio Input and Audio Response", "Audio Summarization", "Text-to-audio Narration", "Audio Transcription"], file_attachment: discord.Attachment | None, message: str | None):
    if "/openai_gpt_audio" not in SamsonConfig[str(ctx.user.id)]["Banned Application Commands"]:
        if SamsonConfig[str(Samson.application_id)]["Current LLM Usage"] < OVERALL_LLM_USAGE_LIMIT:
            if SamsonConfig[str(ctx.user.id)]["Current LLM Usage"] < WEEKLY_LLM_USAGE_LIMIT:
                if await CheckingUserCurrentCommandUsage(ctx.user.id):
                    instruction = INSTRUCTION_LISTS[SamsonConfig[str(ctx.user.id)]["Samson Roleplay"]]
                    if str(ctx.channel).startswith("Direct Message"):
                        channelType = "Private DM"
                    else:
                        channelType = "Public Discord Server"
                    if keep_secret == "Yes":
                        await ctx.response.defer(ephemeral=True)
                    else:
                        await ctx.response.defer()
                    if use_cases.startswith(("Audio Input and Audio Response", "Audio Summarization", "Audio Transcription")):
                        if file_attachment is None:
                            await ctx.followup.send("Please upload an audio input in WAV or MP3 format!")
                            await DiscordApplicationCommandLog(ctx, "/openai_gpt_audio", f"Denied/User provided empty audio!")
                            return
                    if use_cases.startswith(("Audio Summarization", "Text-to-audio Narration")):
                        if message is None:
                            await ctx.followup.send("Please provide a prompt input!")
                            await DiscordApplicationCommandLog(ctx, "/openai_gpt_audio", f"Denied/User provided empty prompt!")
                            return
                    if file_attachment:
                        fileContent = await file_attachment.read()
                        if len(fileContent) > 50000000:
                            await ctx.followup.send("Your file size exceed 50 MB! OpenAI API can only accepted file below 50 MB for every request!")
                            await DiscordApplicationCommandLog(ctx, "/openai_gpt_audio", "Denied/User uploaded file size exceed 50 MB!")
                            return
                        mime = magic.from_buffer(fileContent, mime=True)
                        fileExt = mimetypes.guess_extension(mime) or ""
                        if not fileExt.endswith((".wav", ".mp3")):
                            await ctx.followup.send("Please upload your audio attachment in WAV or MP3 format!")
                            await DiscordApplicationCommandLog(ctx, "/openai_gpt_audio", f"Denied/User provided unacceptable audio file format!")
                            return
                        else:
                            b64AudioData = (await asyncio.to_thread(base64.b64encode, fileContent)).decode('utf-8')
                    else:
                        fileExt = ''
                        b64AudioData = ''
                    if use_cases in ["Audio Input and Audio Response", "Audio Transcription"]:
                        userInput = {"Audio Prompt": [b64AudioData, fileExt.replace(".", "")]}
                    elif use_cases == "Audio Summarization":
                        userInput = {"Audio Prompt": [b64AudioData, fileExt.replace(".", "")], "Text Prompt": message}
                    else:
                        userInput = {"Text Prompt": message}
                    if use_cases == "Audio Transcription":
                        model = "gpt-transcribe"
                    else:
                        model = "gpt-audio-1.5"
                    textReply, audioReply = await gpt_text_and_audio_only(ctx, userInput, instruction, use_cases, channelType, model)
                    if audioReply != "No audio data was generated!":
                        audioData, saveAudioPath = audioReply.split("::")
                        textReply = textReply.replace(f"\nAudio is saved at `{saveAudioPath}`", '')
                        audioData = BytesIO(base64.b64decode(audioData))
                        async with aiofiles.open(saveAudioPath, mode="wb") as audioFile:
                            await audioFile.write(audioData.getbuffer())
                        files = [discord.File(fp=audioData, filename="SamsonResponse.wav")]
                    else:
                        files = []
                    if len(textReply) > 1500:
                        files.append(discord.File(fp=BytesIO(textReply.encode('utf-8')), filename="SamsonTextResponse.txt"))
                        await ctx.followup.send("", files=files)
                    else:
                        await ctx.followup.send(textReply, files=files)
                    await DiscordApplicationCommandLog(ctx, "/openai_gpt_audio", f"Approved/OpenAI Audio model {model} successfully responded to user prompt!")
                else:
                    await ctx.response.defer(ephemeral=True)
                    await ctx.followup.send(f"You have reached the daily maximum command usage!")
                    await DiscordApplicationCommandLog(ctx, "/openai_gpt_audio", f"Denied/User has reached their daily command usage limit!")
            else:
                await ctx.response.defer(ephemeral=True)
                await ctx.followup.send("You have used up your weekly Samson LLM usage! Please wait for the value to reset on the first day of next week!")
                await DiscordApplicationCommandLog(ctx, "/openai_gpt_audio", f"Denied/User has reached their weekly LLM usage limit!")
        else:
            await ctx.response.defer(ephemeral=True)
            await ctx.followup.send("Samson LLM API usage has reached it limit! Please wait for the value to reset on the first day of next month!")
            await DiscordApplicationCommandLog(ctx, "/openai_gpt_audio", f"Denied/Samson has reached the monthly LLM usage limit!")
    else:
        await ctx.response.defer(ephemeral=True)
        await ctx.followup.send("You are banned from using this application command by my owner!")
        await DiscordApplicationCommandLog(ctx, "/openai_gpt_audio", f"Denied/User is banned from using the command!")


@Samson.tree.command(name="google_gemini_audio", description="Interacting with Google Gemini audio models")
@app_commands.describe(
    keep_secret="Select Yes if you want the output only visible between you and me!",
    use_cases="Please select the following options",
    message="(OPTIONAL) Input your prompt",
    file_attachment="(OPTIONAL) Please Upload Only audio with .wav or .mp3 formats",
)
async def google_gemini_audio(ctx, keep_secret: Literal["Yes", "No"], use_cases: Literal["Audio Summarization", "Text-to-audio Narration", "Audio Transcription"], message: str | None, file_attachment: discord.Attachment | None) -> None:
    if "/google_gemini_audio" not in SamsonConfig[str(ctx.user.id)]["Banned Application Commands"]:
        if SamsonConfig[str(Samson.application_id)]["Current LLM Usage"] < OVERALL_LLM_USAGE_LIMIT:
            if SamsonConfig[str(ctx.user.id)]["Current LLM Usage"] < WEEKLY_LLM_USAGE_LIMIT:
                if await CheckingUserCurrentCommandUsage(ctx.user.id):
                    instruction = INSTRUCTION_LISTS[SamsonConfig[str(ctx.user.id)]["Samson Roleplay"]]
                    if str(ctx.channel).startswith("Direct Message"):
                        channelType = "Private DM"
                    else:
                        channelType = "Public Discord Server"
                    if keep_secret == "Yes":
                        await ctx.response.defer(ephemeral=True)
                    else:
                        await ctx.response.defer()
                    if use_cases in ["Audio Summarization", "Audio Transcription"]:
                        if file_attachment is None:
                            await ctx.followup.send("Please upload an audio input in WAV or MP3 format!")
                            await DiscordApplicationCommandLog(ctx, "/google_gemini_audio", f"Denied/User provided empty audio!")
                            return
                    if use_cases in ["Text-to-audio Narration", "Audio Summarization"]:
                        if message is None:
                            await ctx.followup.send("Please provide a prompt input!")
                            await DiscordApplicationCommandLog(ctx, "/google_gemini_audio", f"Denied/User provided empty prompt!")
                            return
                    model = "gemini-4-argon" if use_cases == "Audio Summarization" else "gemini-3.8-flash-tts" if use_cases == "Text-to-audio Narration" else "gemini-3.5-transcribe"
                    userInput = {}
                    if file_attachment:
                        fileContent = await file_attachment.read()
                        if len(fileContent) > 100000000:
                            await ctx.followup.send("Your file size exceed 100 MB! Gemini API can only accepted file below 100 MB for every request!")
                            await DiscordApplicationCommandLog(ctx, "/google_gemini_audio", "Denied/User uploaded file size exceed 100 MB!")
                            return
                        mime = magic.from_buffer(fileContent, mime=True)
                        fileExt = mimetypes.guess_extension(mime) or ""
                        if not fileExt.endswith((".wav", ".mp3")):
                            await ctx.followup.send("Please upload your audio attachment in WAV or MP3 format!")
                            await DiscordApplicationCommandLog(ctx, "/google_gemini_audio", f"Denied/User provided unacceptable audio file format!")
                            return
                        else:
                            fileExt = fileExt.replace('.', '')
                            b64AudioData = (await asyncio.to_thread(base64.b64encode, fileContent)).decode('utf-8')
                            if use_cases == "Audio Summarization":
                                userInput = {"Audio": [b64AudioData, f"audio/{fileExt}", "audio"], "Text": message}
                            if use_cases == "Audio Transcription":
                                userInput = {"Audio": [b64AudioData, f"audio/{fileExt}", "audio"]}
                    if use_cases == "Text-to-audio Narration":
                        userInput = {"Text": message}

                    replyData = await gemini_text_and_picture_and_audio_only(ctx, userInput, model, SamsonConfig[str(ctx.user.id)]["Gemini Reasoning Effort"], instruction, channelType)
                    if use_cases == "Text-to-audio Narration":
                        if replyData != "No audio data was generated!":
                            audioData, saveAudioPath = replyData.split("::")
                            audioData = BytesIO(base64.b64decode(audioData))
                            async with aiofiles.open(saveAudioPath, mode="wb") as audioFile:
                                await audioFile.write(audioData.getbuffer())
                            await ctx.followup.send("", file=discord.File(fp=audioData, filename="SamsonResponse.wav"))
                        else:
                            await ctx.followup.send(replyData)
                    else:
                        if len(replyData) > 1500:
                            await ctx.followup.send("", file=discord.File(fp=BytesIO(replyData.encode('utf-8')), filename="SamsonResponse.md"))
                        else:
                            await ctx.followup.send(replyData)
                    await DiscordApplicationCommandLog(ctx, "/google_gemini_audio", f"Approved/Gemini Audio model {model} successfully responded to user prompt!")
                else:
                    await ctx.response.defer(ephemeral=True)
                    await ctx.followup.send(f"You have reached the daily maximum command usage!")
                    await DiscordApplicationCommandLog(ctx, "/google_gemini_audio", f"Denied/User has reached their daily command usage limit!")
            else:
                await ctx.response.defer(ephemeral=True)
                await ctx.followup.send("You have used up your weekly Samson LLM usage! Please wait for the value to reset on the first day of next week!")
                await DiscordApplicationCommandLog(ctx, "/google_gemini_audio", f"Denied/User has reached their weekly LLM usage limit!")
        else:
            await ctx.response.defer(ephemeral=True)
            await ctx.followup.send("Samson LLM API usage has reached it limit! Please wait for the value to reset on the first day of next month!")
            await DiscordApplicationCommandLog(ctx, "/google_gemini_audio", f"Denied/Samson has reached the monthly LLM usage limit!")
    else:
        await ctx.response.defer(ephemeral=True)
        await ctx.followup.send("You are banned from using this application command by my owner!")
        await DiscordApplicationCommandLog(ctx, "/google_gemini_audio", f"Denied/User is banned from using the command!")


@Samson.tree.command(name="clear_last_message", description="Delete the last specified number of messages in this server channel.")
@app_commands.describe(messagenum="How many previous message you want to delete?")
@app_commands.guild_only
async def clear_last_message(ctx, messagenum: int):
    await ctx.response.defer(ephemeral=True)
    if "/clear_last_message" not in SamsonConfig[str(ctx.user.id)]["Banned Application Commands"]:
        if await CheckingUserCurrentCommandUsage(ctx.user.id):
            await ctx.channel.purge(limit=messagenum)
            await ctx.followup.send("COMMAND SUCCESSFULLY EXECUTED!")
            await DiscordApplicationCommandLog(ctx, "/clear_last_message", f"Approved/Samson successfully deleted the last {messagenum} messages from the server channel!")
        else:
            await ctx.followup.send(f"You have reached the daily maximum command usage!")
            await DiscordApplicationCommandLog(ctx, "/clear_last_message", f"Denied/User has reached their daily command usage limit!")
    else:
        await ctx.followup.send("You are banned from using this application command by my owner!")
        await DiscordApplicationCommandLog(ctx, "/clear_last_message", f"Denied/User is banned from using the command!")


@Samson.tree.command(name="clear_all_message", description="Delete all messages in this server channel.")
@app_commands.guild_only
async def clear_all_message(ctx):
    if "/clear_all_message" not in SamsonConfig[str(ctx.user.id)]["Banned Application Commands"]:
        if await CheckingUserCurrentCommandUsage(ctx.user.id):
            await ctx.response.defer()
            async for message in ctx.channel.history():  # Fetch message history
                await message.delete()
            await DiscordApplicationCommandLog(ctx, "/clear_all_message", f"Approved/Samson successfully deleted all past messages from the server channel!")
        else:
            await ctx.response.defer(ephemeral=True)
            await ctx.followup.send(f"You have reached the daily maximum command usage!")
            await DiscordApplicationCommandLog(ctx, "/clear_all_message", f"Denied/User has reached their daily command usage limit!")
    else:
        await ctx.response.defer(ephemeral=True)
        await ctx.followup.send("You are banned from using this application command by my owner!")
        await DiscordApplicationCommandLog(ctx, "/clear_all_message", f"Denied/User is banned from using the command!")


@Samson.tree.command(name="clear_user_message", description="Delete the last specified number of messages originated from the mentioned user.")
@app_commands.describe(user="Mention a user in the server, e.g., @user123", messagenum="How many previous message you want to delete?")
@app_commands.guild_only
async def clear_user_message(ctx, user: discord.User, messagenum: int):
    if "/clear_user_message" not in SamsonConfig[str(ctx.user.id)]["Banned Application Commands"]:
        if await CheckingUserCurrentCommandUsage(ctx.user.id):
            await ctx.response.defer()
            counter = 0
            async for message in ctx.channel.history():  # Fetch message history
                if message.author.name == user.name:
                    await message.delete()
                    counter += 1
                if counter == messagenum:
                    break
            await ctx.followup.send(f"Last {messagenum} messages from {user.name} has been deleted!")
            await DiscordApplicationCommandLog(ctx, "/clear_user_message", f"Approved/Samson successfully deleted the last {messagenum} messages from user {user.name} (ID - {user.id} in the server channel!")
        else:
            await ctx.followup.send(f"You have reached the daily maximum command usage!")
            await DiscordApplicationCommandLog(ctx, "/clear_user_message", f"Denied/User has reached their daily command usage limit!")
    else:
        await ctx.followup.send("You are banned from using this application command by my owner!")
        await DiscordApplicationCommandLog(ctx, "/clear_user_message", f"Denied/User is banned from using the command!")


@Samson.tree.command(name="direct_message", description="Tell Knight Samson to be a messenger to send a message to a mentioned user.")
@app_commands.describe(member="Mention a user in the server, e.g., @user123", message="Your message to be delivered by Knight Samson.")
@app_commands.guild_only
async def direct_message(ctx, member: discord.User, message: str):
    await ctx.response.defer(ephemeral=True)
    if "/direct_message" not in SamsonConfig[str(ctx.user.id)]["Banned Application Commands"]:
        if await CheckingUserCurrentCommandUsage(ctx.user.id):
            if member.id != Samson.application_id:
                try:
                    await member.send(f"A Discord User **{ctx.user.name} (ID {ctx.user.id})** want me to send you the following message:\n`{message}`")
                    await ctx.followup.send(f"Message is delivered!")
                    await DiscordApplicationCommandLog(ctx, "/direct_message", f"Approved/Samson successfully sent message '{message}' to Private DM channel with user {member.name} (ID - {member.id})")
                except discord.Forbidden:
                    await ctx.followup.send(f"I can't DM {member.name}. User might have DMs disabled.")
                    await DiscordApplicationCommandLog(ctx, "/direct_message", f"Denied/Error: User might have DMs disabled.")
                except Exception as e:
                    await ctx.followup.send(f"An error occurred: {e}")
                    await DiscordApplicationCommandLog(ctx, "/direct_message", f"Denied/Error: {e}")
            else:
                await DiscordApplicationCommandLog(ctx, "/direct_message", f"Denied/TSamson cannot send DM message to itself!")
                await ctx.followup.send(f"Samson cannot send DM message to itself!")
        else:
            await ctx.followup.send(f"You have reached the daily maximum command usage!")
            await DiscordApplicationCommandLog(ctx, "/direct_message", f"Denied/User has reached their daily command usage limit!")
    else:
        await ctx.followup.send("You are banned from using this application command by my owner!")
        await DiscordApplicationCommandLog(ctx, "/direct_message", f"Denied/User is banned from using the command!")


@Samson.tree.command(name="clear_samson_dm_messages", description="Delete all direct messages sent by Knight Samson to you")
async def clear_samson_dm_messages(ctx):
    await ctx.response.defer(ephemeral=True)
    async for message in ctx.user.history():
        if message.author == Samson.user:
            await message.delete()
    await DiscordApplicationCommandLog(ctx, "/clear_samson_dm_messages", f"Approved/Samson successfully deleted all past messages sent to user Private DM channel!")
    await ctx.followup.send("All DM messages sent by me have been deleted.")


@Samson.event
async def on_member_join(member):
    async with ConfigLock:
        if not SamsonConfig.get(str(member.id), None):
            SamsonConfig[str(member.id)] = {"Current command usage limit": COMMAND_USAGE, "Samson Roleplay": "Medieval", "Banned Application Commands": [], "OpenAI Model": DEFAULT_GPT_MODEL, "OpenAI Reasoning Effort": "medium", "Gemini Model": DEFAULT_GEMINI_MODEL, "Gemini Reasoning Effort": "medium", "Latest OpenAI Conversation ID": {"Medieval": "", "Futuristic": "", "Romantic": "", "Modern Day": "", "Military": "", "Horror": "", "Fitness Coach": "", "Viking": "", "Samurai": "", "Comedian": "", "Pirate": "", "Magician": "", "Caveman": ""}, "Latest Gemini Conversation ID": {"Medieval": "", "Futuristic": "", "Romantic": "", "Modern Day": "", "Military": "", "Horror": "", "Fitness Coach": "", "Viking": "", "Samurai": "", "Comedian": "", "Pirate": "", "Magician": "", "Caveman": ""}, "Preferred LLM Provider": DEFAULT_LLM_PROVIDER, "Current LLM Usage": 0}
            print(f"Adding user ID: {member.id} to Samson Configuration File")
            await TaskLogging(f"# {time.ctime(time.time())}\n\n---\n\n"
                              f"## New Users Added To Samson Configuration File\n"
                              f"- New User `{member.name}` **(ID {member.id})** From Mutual Server `{member.guild.name}` **(ID {member.guild.id})** was `ADDED` to Samson Configuration File!\n\n---\n\n")
            async with aiofiles.open(CONFIG_FILE_PATH, "w") as file:
                await file.write(json.dumps(SamsonConfig, indent=4))


@Samson.event
async def on_member_remove(member):
    async with ConfigLock:
        if SamsonConfig.get(str(member.id), None):
            currentExistingMemberIDStillHaveMutualServer = {str(member.id): False}
            for guild in Samson.guilds:
                for m in guild.members:
                    if m.id == member.id:
                        currentExistingMemberIDStillHaveMutualServer[str(member.id)] = True
                        break
            if not currentExistingMemberIDStillHaveMutualServer[str(member.id)]:
                SamsonConfig.pop(str(member.id), None)
                print(f"Removing user ID: {member.id} from Samson Configuration File!")
                await TaskLogging(f"# {time.ctime(time.time())}\n\n---\n\n"
                                  f"## Previous Users Removed From Samson Configuration File\n"
                                  f"- Samson No Longer Shared Any Mutual Server With User ID `{member.id}` - User is now removed from Samson Configuration File!\n\n---\n\n")
            async with aiofiles.open(CONFIG_FILE_PATH, "w") as file:
                await file.write(json.dumps(SamsonConfig, indent=4))


@Samson.event
async def on_message(message):

    await Samson.process_commands(message)

    # Ignore messages from the bots
    if message.author.id == Samson.user.id:
        return

    if str(message.channel).startswith("Direct Message") or Samson.user.mentioned_in(message):
        if SamsonConfig[str(Samson.application_id)]["Current LLM Usage"] < OVERALL_LLM_USAGE_LIMIT:
            if SamsonConfig[str(message.author.id)]["Current LLM Usage"] < WEEKLY_LLM_USAGE_LIMIT:
                if SamsonConfig[str(message.author.id)]["Preferred LLM Provider"] == "OpenAI":
                    reply = await gpt_text_and_picture_inputs_only(message, message.content, SamsonConfig[str(message.author.id)]["OpenAI Model"], SamsonConfig[str(message.author.id)]["OpenAI Reasoning Effort"], INSTRUCTION_LISTS[SamsonConfig[str(message.author.id)]["Samson Roleplay"]], [], "Private DM")
                else:
                    reply = await gemini_text_and_picture_and_audio_only(message, {"Text": message.content},  SamsonConfig[str(message.author.id)]["Gemini Model"], SamsonConfig[str(message.author.id)]["Gemini Reasoning Effort"], INSTRUCTION_LISTS[SamsonConfig[str(message.author.id)]["Samson Roleplay"]], "Private DM")
                if len(reply) > 1500:
                    replyFile = discord.File(fp=BytesIO(reply.encode('utf-8')), filename="SamsonResponse.md")
                    await message.reply("", file=replyFile)
                else:
                    await message.reply(reply)
            else:
                await message.reply("You have used up your weekly Samson LLM usage! Please wait for the value to reset on the first day of next week!")
        else:
            await message.reply("Samson LLM API usage has reached it limit! Please wait for the value to reset on the first day of next month!")

Samson.run(DISCORD_API)
