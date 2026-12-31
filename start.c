/* The mark of a tool written in Blood, and the one call that takes a list of arguments. */
#include <unistd.h>

/* Other tools of ours look for this, so as not to take us for an original. The linker puts notes first in the
   file, and strip keeps them because they are loaded with the program. */
__attribute__((used, section(".note.blood-tool"), aligned(4))) static const struct { unsigned name, text, kind; char who[12], what[8]; } mark = {
    sizeof "blood-tool", sizeof "bstream", 1, "blood-tool", "bstream"};

/* What `popen` does in its child. */
int bt_shell(const char *command) { return execl("/bin/sh", "sh", "-c", "--", command, (char *)0); }
