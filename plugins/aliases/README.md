# Aliases
This plugin is used to replace certain parts in your code dynamically. This can be for example used for your datapack version so it's synced across all dialogs / tellraws etc

It works in both json and mcfunction files

> [!TIP]
> This plugin is fully compatable with bolt

# Usage
In your beet config file, you can create a new meta field called ``aliases`` with the following structure:

<img src="https://theblackswitch.com/assets/images/file_structure/json_object.png" style="image-rendering: pixelated"> meta<br>
┗ <img src="https://theblackswitch.com/assets/images/file_structure/json_list.png" style="image-rendering: pixelated"> **aliases**: a list of individual aliases<br>
&emsp;┗ <img src="https://theblackswitch.com/assets/images/file_structure/json_object.png" style="image-rendering: pixelated"> an alias object<br>
&emsp;&emsp;┣ <img src="https://theblackswitch.com/assets/images/file_structure/json_string.png" style="image-rendering: pixelated"> **regex**: a regex used to match the alias<br>
&emsp;&emsp;┣ <img src="https://theblackswitch.com/assets/images/file_structure/json_string.png" style="image-rendering: pixelated"> **replace**: a substitution for all regex matches<br>
&emsp;&emsp;┗ <img src="https://theblackswitch.com/assets/images/file_structure/json_integer.png" style="image-rendering: pixelated"> **count**: *Optional* the max ammount of matches per function line or whole json file