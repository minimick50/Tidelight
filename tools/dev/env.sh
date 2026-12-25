# env.sh : where things are. The other scripts here read it. S is the folder for logs, pictures and copies; nothing in it has to be kept
P=${TL_P:-/home/user/tidelight}; R=/home/user/tidelight-repo; DEV=/home/user/tidelight/tools/dev
S=${TL_S:-/tmp/claude-0/s/398655380597/scratchpad}
mkdir -p $S/logs $S/ab $S/ck $S/win
export VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json
