<img src="./project/res/images/cameldl_logo.png" alt="Logo" align="left" height="120"/> <br>

# CAMEL DL <br> [![GitHub](https://img.shields.io/badge/GitHub-Repository-181717.svg?logo=github)](https://github.com/ADOGamedev/CamelDL2) [![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0) [![Version](https://img.shields.io/badge/version-2.1-brightgreen.svg)](https://github.com/ADOGamedev/CamelDL2/releases) [![Status](https://img.shields.io/badge/status-in%20development-yellow)]()

<br>
CamelDL is a simple Python application that allows you to download songs by pasting URLs or with a search query. It is user-friendly: just search and download.
<br><br>

<table style="border-collapse: collapse; border: none;">
  <tr style="border: none;">
    <td style="border: none; padding: 4px;"><img src="screenshots/screenshot1.png" width="600" alt="Screenshot 1"></td>
    <td style="border: none; padding: 4px;"><img src="screenshots/screenshot2.png" width="600" alt="Screenshot 2"></td>
  </tr>
  <tr style="border: none;">
    <td style="border: none; padding: 4px;"><img src="screenshots/screenshot3.png" width="600" alt="Screenshot 3"></td>
    <td style="border: none; padding: 4px;"><img src="screenshots/screenshot4.png" width="600" alt="Screenshot 4"></td>
  </tr>
</table>
<br><br>

## Features
- **Search by query**: directly enter key words and a list of matching albums and songs will be shown.

- **Visualize progress**: the download task shows a progress bar indicating how many songs were downloaded. It also turns red if there is any error in that download.

- #### **Settings**:
  - **SpotDL threads**: select how many songs will be downloaded simultaneously in a certain task.

  - **Max download tasks**: choose how many download tasks can be active at the same time.
  
  - **Number of search results**: control how many search results will appear when searching a query.
  
  - **Default download path**: the path that pre-opens when downloading a song.
  
  - **Make album subfolder**: a bool which says whether or not a folder should be created inside the download folder with the album's name.
  
  - **Browser**: select which browser you use so yt-dlp can retrieve the cookies if necessary.
  
  - **Cookies file location**: manually choose a cookies file.

> [!NOTE]
> When the cookies file is selected it will be copied into the config folder of the app.


## How does it work
- **UI**: made with [PySide6](https://pypi.org/project/PySide6/).
- **Searching**: uses [ytmusicapi](https://github.com/sigma67/ytmusicapi) for retrieving data from YTMusic based on the search query.
- **Downloading**: it mainly uses [spotdl](https://github.com/spotdl/spotify-downloader) but in case it malfunctions, tries directly with [yt-dlp](https://github.com/yt-dlp/yt-dlp).

## License and disclaimer

Distributed under the [GPL v3.0 license](LICENSE).

**Use this application responsibly**

This project is provided for educational and private use.

- You are solely responsible for any misuse of this software.
- Respect policies of third-party platforms (such as YTMusic).