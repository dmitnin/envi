class Config:
    DEFAULT_GIT_LOG_N = 10
    GIT_LOG_N_AFTER_COMMIT = 3
    GIT_LOG_N_AFTER_PUSH = 10

    LOG_SHELL_COMMANDS = True
    PROMPT_SHOW_CURRENT_BRANCH = True
    EXPAND_UNTRACKED_DIRS = True  # List the files inside untracked directories
    MAX_UNPUSHED_COMMITS_SHOWN = 9  # In the prompt, more show as "9+"
