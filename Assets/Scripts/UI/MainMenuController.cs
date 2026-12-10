using UnityEngine;
using UnityEngine.SceneManagement;

namespace XingYueYouChai.UI
{
    /// <summary>
    /// 处理开始菜单中的按钮功能。
    /// </summary>
    public sealed class MainMenuController : MonoBehaviour
    {
        [SerializeField] private string gameSceneName = "SampleScene";

        public void StartGame()
        {
            Time.timeScale = 1f;
            SceneManager.LoadScene(gameSceneName);
        }

        public void QuitGame()
        {
            Application.Quit();

#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#endif
        }
    }
}
