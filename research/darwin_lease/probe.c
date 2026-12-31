/* Native SDK capability probe only; not linked to Slay.
 * Accept an inherited, private generated fixture directory descriptor.
 * No namespace mutation, flag changes, ACL changes, or privilege adjustment.
 */
#ifndef __APPLE__
#error "requires the native Darwin SDK"
#endif

#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

#if defined(F_SETLEASE) && defined(F_GETLEASE)
static int unavailable(int error)
{
    return error == EPERM || error == EACCES || error == ENOTSUP ||
           error == EINVAL || error == ENOSYS || error == ENOTTY;
}

static int observe(int fd, const char *when)
{
    errno = 0;
    int value = fcntl(fd, F_GETLEASE);
    int error = errno;
    if (value == F_UNLCK) {
        printf("%s: F_GETLEASE reports no lease\n", when);
        return 0;
    }
    if (value == -1 && unavailable(error)) {
        printf("%s: F_GETLEASE unavailable: errno=%d (%s)\n",
               when, error, strerror(error));
        return 0;
    }
    fprintf(stderr, "%s: unexpected lease status=%d errno=%d\n",
            when, value, error);
    return 1;
}
#endif

int main(int argc, char **argv)
{
    if (argc != 2 || geteuid() == 0) {
        fprintf(stderr, "requires unprivileged inherited fixture descriptor\n");
        return 1;
    }
    char *end;
    errno = 0;
    long descriptor = strtol(argv[1], &end, 10);
    if (errno || end == argv[1] || *end || descriptor < 3 || descriptor > INT_MAX) {
        fprintf(stderr, "invalid fixture descriptor\n");
        return 1;
    }
    int fd = (int)descriptor;
    struct stat st;
    if (fstat(fd, &st) != 0 || !S_ISDIR(st.st_mode) ||
        st.st_uid != geteuid() || (st.st_mode & 07777) != 0700) {
        fprintf(stderr, "fixture must be a directory owned by current user, mode 0700\n");
        return 1;
    }
#if defined(F_SETLEASE) && defined(F_GETLEASE)
    if (observe(fd, "before") != 0) {
        return 1;
    }
    errno = 0;
    int value = fcntl(fd, F_SETLEASE, F_RDLCK);
    int error = errno;
    if (value == 0) {
        /* This is not a success gate. Release our unexpected lease and
         * stop rather than attempting any namespace operation.
         */
        int release = fcntl(fd, F_SETLEASE, F_UNLCK);
        int release_error = errno;
        fprintf(stderr, "unexpected lease grant; release=%d errno=%d\n",
                release, release_error);
        return 1;
    }
    if (value != -1 || !unavailable(error)) {
        fprintf(stderr, "unexpected lease result=%d errno=%d\n", value, error);
        return 1;
    }
    printf("directory read lease refused: errno=%d (%s)\n",
           error, strerror(error));
    if (observe(fd, "after") != 0) {
        return 1;
    }
    puts("CLASSIFICATION: lease not granted in this unprivileged fixture");
#else
    (void)fd;
    puts("CLASSIFICATION: installed SDK does not expose both lease constants; no runtime request");
#endif
    return 0;
}
