# FAQ

**Why does Env Check warn that the save path is not visible in MoviePilot?**
If the directory is mounted only in the downloader container, downloads still work normally. Mount the same volume into MoviePilot if you want to browse subdirectories in the dialog.

**Why are no indexers preinstalled?**
To remain neutral and compliant, this plugin only queries indexers you configure in your own Jackett or Prowlarr instance.
