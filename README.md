# Numbers for the marks of excellence

Once a day a job gets the average damage for the marks of excellence from the Wargaming.net Public API (Europe, North America, Asia)
and publishes it as small files with GitHub Pages. The marks panel of the Voker Modpack for [World of Tanks](https://worldoftanks.eu)
downloads the file of its game server. The files are replaced every day, old ones are not kept.

The Wargaming application ID is only in the secret `WG_APPLICATION_ID` of this project. Never write it into a file.

Set up: Settings, Pages, Source: **GitHub Actions**. Settings, Secrets and variables, Actions, New repository secret:
`WG_APPLICATION_ID`. Then Actions, Marks numbers, Run workflow.

© Wargaming.net. All rights reserved. This is a project of a player. It is not made, checked or supported by Wargaming.
Support for the game: https://www.support.wargaming.net
