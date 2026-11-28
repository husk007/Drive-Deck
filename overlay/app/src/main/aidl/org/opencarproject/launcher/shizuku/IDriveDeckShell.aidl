// DriveDeck: runs as the shell user through Shizuku (UserService).
package org.opencarproject.launcher.shizuku;

import android.view.Surface;

interface IDriveDeckShell {
    /** Reserved transaction code used by Shizuku to stop the service. */
    void destroy() = 16777114;

    /** Runs `sh -c command`; returns "exit=<code>" + newline + combined output. */
    String exec(String command) = 1;

    /** Trusted virtual display rendering into the car surface; returns its ID or -1 (see lastError). */
    int createDisplay(in Surface surface, int width, int height, int dpi) = 2;

    void releaseDisplay(int displayId) = 3;

    String lastError() = 4;
}
