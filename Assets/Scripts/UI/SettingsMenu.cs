using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace XingYueYouChai.UI
{
    /// <summary>
    /// 管理分辨率和音乐音量设置。
    /// 开始菜单和暂停菜单可以共用这个脚本。
    /// </summary>
    public sealed class SettingsMenu : MonoBehaviour
    {
        private const string VolumeKey = "MusicVolume";
        private const string ResolutionWidthKey = "ResolutionWidth";
        private const string ResolutionHeightKey = "ResolutionHeight";

        [SerializeField] private GameObject previousPanel;
        [SerializeField] private GameObject settingsPanel;
        [SerializeField] private Dropdown resolutionDropdown;
        [SerializeField] private Slider volumeSlider;
        [SerializeField] private Text volumeValueText;

        private readonly List<Resolution> resolutions = new List<Resolution>();

        private void Awake()
        {
            BuildResolutionOptions();

            float savedVolume = PlayerPrefs.GetFloat(VolumeKey, 1f);
            volumeSlider.SetValueWithoutNotify(savedVolume);
            SetMusicVolume(savedVolume);
        }

        public void OpenSettings()
        {
            previousPanel.SetActive(false);
            settingsPanel.SetActive(true);
        }

        public void CloseSettings()
        {
            settingsPanel.SetActive(false);
            previousPanel.SetActive(true);
        }

        public void SetResolution(int optionIndex)
        {
            if (optionIndex < 0 || optionIndex >= resolutions.Count)
            {
                return;
            }

            Resolution resolution = resolutions[optionIndex];
            Screen.SetResolution(
                resolution.width,
                resolution.height,
                Screen.fullScreenMode);

            PlayerPrefs.SetInt(ResolutionWidthKey, resolution.width);
            PlayerPrefs.SetInt(ResolutionHeightKey, resolution.height);
            PlayerPrefs.Save();
        }

        public void SetMusicVolume(float volume)
        {
            volume = Mathf.Clamp01(volume);
            AudioListener.volume = volume;
            volumeValueText.text = Mathf.RoundToInt(volume * 100f) + "%";

            PlayerPrefs.SetFloat(VolumeKey, volume);
            PlayerPrefs.Save();
        }

        private void BuildResolutionOptions()
        {
            resolutionDropdown.ClearOptions();
            List<string> optionNames = new List<string>();

            int savedWidth = PlayerPrefs.GetInt(
                ResolutionWidthKey,
                Screen.currentResolution.width);
            int savedHeight = PlayerPrefs.GetInt(
                ResolutionHeightKey,
                Screen.currentResolution.height);
            int selectedIndex = 0;

            foreach (Resolution resolution in Screen.resolutions)
            {
                bool alreadyAdded = resolutions.Exists(item =>
                    item.width == resolution.width &&
                    item.height == resolution.height);

                if (alreadyAdded)
                {
                    continue;
                }

                resolutions.Add(resolution);
                optionNames.Add(resolution.width + " × " + resolution.height);

                if (resolution.width == savedWidth && resolution.height == savedHeight)
                {
                    selectedIndex = resolutions.Count - 1;
                }
            }

            resolutionDropdown.AddOptions(optionNames);
            resolutionDropdown.SetValueWithoutNotify(selectedIndex);
            resolutionDropdown.RefreshShownValue();
        }
    }
}
