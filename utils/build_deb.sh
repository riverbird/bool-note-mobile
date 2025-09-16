fpm -s dir -t deb -n boolnote -v 0.2.0 --description "BoolHub Note App." \
	--maintainer "Hunter Zhang <riverbird@aliyun.com>" \
	--architecture amd64 \
	-C /home/riverbird/project/bool-note-mobile/build/linux \
	.=usr/local/bool-note \
	bool-note.desktop=/usr/share/applications/bool-note.desktop
