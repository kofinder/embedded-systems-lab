PROFILE = generic
ifeq ($(strip $(MODE)),)
MODE = passive
endif
ifeq ($(origin MODEL),file)
MODEL = @menagerie
endif
