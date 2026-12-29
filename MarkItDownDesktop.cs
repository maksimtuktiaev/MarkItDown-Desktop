using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using System.Windows.Forms;

internal static class Program
{
    [STAThread]
    private static void Main(string[] args)
    {
        if (args.Length == 2 && args[0] == "--self-test")
        {
            RunConversionTest(args[1]);
            return;
        }
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        using (var window = new ConverterWindow())
        {
            if (args.Length == 1 && args[0] == "--smoke-test-window")
            {
                var timer = new Timer { Interval = 500 };
                timer.Tick += (sender, eventArgs) =>
                {
                    timer.Dispose();
                    window.Close();
                };
                window.Shown += (sender, eventArgs) => timer.Start();
            }
            Application.Run(window);
        }
    }

    private static void RunConversionTest(string report)
    {
        string directory = Path.Combine(Path.GetTempPath(), Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(directory);
        try
        {
            string source = Path.Combine(directory, "Проверка.html");
            File.WriteAllText(source, "<h1>MarkItDown installer test</h1>");
            string output = Converter.ConvertFile(source, directory);
            if (!File.ReadAllText(output).Contains("# MarkItDown installer test"))
                throw new IOException("Packaged conversion failed.");
            File.WriteAllText(report, "OK");
        }
        finally
        {
            Directory.Delete(directory, true);
        }
    }
}

internal static class Converter
{
    internal static readonly string OutputFolder = Path.Combine(
        Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
        @"MarkItDown Desktop\Results");
    private static readonly string Executable = Path.Combine(
        Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
        @"Programs\MarkItDown\Scripts\markitdown.exe");
    private static readonly string BundledExecutable = Path.Combine(
        AppDomain.CurrentDomain.BaseDirectory, @"backend\MarkItDown Backend.exe");

    internal static string ConvertFile(string input, string outputFolder)
    {
        if (!File.Exists(input))
            throw new IOException("Выберите существующий файл.");
        string executable = File.Exists(BundledExecutable) ? BundledExecutable : Executable;
        if (!File.Exists(executable))
            throw new IOException("MarkItDown не найден: " + executable);

        Directory.CreateDirectory(outputFolder);
        string temporary = Path.Combine(outputFolder, Guid.NewGuid().ToString("N") + ".tmp");
        try
        {
            var start = new ProcessStartInfo(executable, Quote(input) + " -o " + Quote(temporary))
            {
                UseShellExecute = false,
                CreateNoWindow = true,
                RedirectStandardError = true,
                StandardErrorEncoding = Encoding.UTF8
            };
            start.EnvironmentVariables["PYTHONIOENCODING"] = "utf-8";
            using (var process = Process.Start(start))
            {
                string error = process.StandardError.ReadToEnd();
                process.WaitForExit();
                if (process.ExitCode != 0)
                    throw new IOException(error.Trim());
            }

            if (!File.Exists(temporary) || string.IsNullOrWhiteSpace(File.ReadAllText(temporary)))
                throw new IOException("MarkItDown не извлёк текст. Если это скан PDF, сначала потребуется OCR.");

            string name = Path.GetFileNameWithoutExtension(input);
            for (int index = 1; ; index++)
            {
                string suffix = index == 1 ? "" : " (" + index + ")";
                string destination = Path.Combine(outputFolder, name + suffix + ".md");
                try
                {
                    File.Move(temporary, destination);
                    return destination;
                }
                catch (IOException)
                {
                    if (!File.Exists(destination))
                        throw;
                }
            }
        }
        finally
        {
            File.Delete(temporary);
        }
    }

    internal static string Quote(string path)
    {
        return "\"" + path + "\"";
    }
}

internal sealed class ConverterWindow : Form
{
    private readonly Button choose;
    private readonly Button folder;
    private readonly Label status;
    private bool busy;

    internal ConverterWindow()
    {
        Text = "MarkItDown";
        Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        StartPosition = FormStartPosition.CenterScreen;
        ClientSize = new Size(660, 400);
        MinimumSize = new Size(550, 370);
        AutoScaleMode = AutoScaleMode.Dpi;
        Font = new Font("Segoe UI", 11);
        BackColor = Color.FromArgb(244, 247, 250);
        ForeColor = Color.FromArgb(21, 39, 61);

        var layout = new TableLayoutPanel
        {
            Dock = DockStyle.Fill, Padding = new Padding(28), ColumnCount = 1, RowCount = 3
        };
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 57));
        layout.RowStyles.Add(new RowStyle(SizeType.Percent, 100));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 86));
        Controls.Add(layout);

        var heading = new Label
        {
            Text = "Конвертер в Markdown", Dock = DockStyle.Fill,
            Font = new Font("Segoe UI Semibold", 21)
        };
        layout.Controls.Add(heading, 0, 0);

        var drop = new TableLayoutPanel
        {
            Dock = DockStyle.Fill, BackColor = Color.White, ColumnCount = 1, RowCount = 2,
            Margin = new Padding(0, 4, 0, 12), Padding = new Padding(12)
        };
        drop.RowStyles.Add(new RowStyle(SizeType.Percent, 55));
        drop.RowStyles.Add(new RowStyle(SizeType.Percent, 45));
        var prompt = new Label
        {
            Text = "Перетащите файлы сюда", Dock = DockStyle.Fill,
            TextAlign = ContentAlignment.BottomCenter, Font = new Font("Segoe UI Semibold", 16)
        };
        choose = new Button
        {
            Text = "Выбрать файлы…", Width = 190, Height = 38,
            Anchor = AnchorStyles.Top, Margin = new Padding(0, 12, 0, 0),
            FlatStyle = FlatStyle.Flat, BackColor = Color.FromArgb(28, 78, 142),
            ForeColor = Color.White
        };
        choose.Click += ChooseFiles;
        drop.Controls.Add(prompt, 0, 0);
        drop.Controls.Add(choose, 0, 1);
        layout.Controls.Add(drop, 0, 1);

        var footer = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 1, RowCount = 2 };
        footer.RowStyles.Add(new RowStyle(SizeType.Percent, 100));
        footer.RowStyles.Add(new RowStyle(SizeType.Absolute, 34));
        status = new Label
        {
            Text = "PDF, Word, Excel, PowerPoint и другие поддерживаемые форматы",
            Dock = DockStyle.Fill, TextAlign = ContentAlignment.MiddleLeft
        };
        folder = new Button { Text = "Открыть папку результатов", AutoSize = true, Anchor = AnchorStyles.Left };
        folder.Click += (sender, args) => OpenOutputFolder(null);
        footer.Controls.Add(status, 0, 0);
        footer.Controls.Add(folder, 0, 1);
        layout.Controls.Add(footer, 0, 2);
        EnableDrop(this);
    }

    private void EnableDrop(Control control)
    {
        control.AllowDrop = true;
        control.DragEnter += (sender, args) =>
        {
            args.Effect = !busy && args.Data.GetDataPresent(DataFormats.FileDrop)
                ? DragDropEffects.Copy : DragDropEffects.None;
        };
        control.DragDrop += async (sender, args) =>
        {
            var paths = args.Data.GetData(DataFormats.FileDrop) as string[];
            if (paths != null)
                await ConvertFiles(paths);
        };
        foreach (Control child in control.Controls)
            EnableDrop(child);
    }

    private async void ChooseFiles(object sender, EventArgs args)
    {
        using (var picker = new OpenFileDialog { Multiselect = true, Filter = "Все файлы|*.*" })
        {
            if (picker.ShowDialog(this) == DialogResult.OK)
                await ConvertFiles(picker.FileNames);
        }
    }

    private async Task ConvertFiles(string[] paths)
    {
        if (busy || paths.Length == 0)
            return;
        busy = true;
        choose.Enabled = false;
        string lastResult = null;
        int converted = 0;
        var errors = new System.Collections.Generic.List<string>();
        try
        {
            foreach (string path in paths)
            {
                status.Text = "Преобразование: " + Path.GetFileName(path);
                try
                {
                    lastResult = await Task.Run(() => Converter.ConvertFile(path, Converter.OutputFolder));
                    converted++;
                }
                catch (Exception error)
                {
                    errors.Add(Path.GetFileName(path) + "\r\n" + error.Message);
                }
            }
            status.Text = converted == 1 && paths.Length == 1
                ? "Готово: " + Path.GetFileName(lastResult)
                : string.Format("Готово: {0} из {1}", converted, paths.Length);
            if (errors.Count > 0)
                MessageBox.Show(this, string.Join("\r\n\r\n", errors.Take(5)), "Ошибки преобразования",
                    MessageBoxButtons.OK, MessageBoxIcon.Warning);
            if (lastResult != null)
                OpenOutputFolder(lastResult);
        }
        finally
        {
            busy = false;
            choose.Enabled = true;
        }
    }

    private void OpenOutputFolder(string selectedFile)
    {
        try
        {
            Directory.CreateDirectory(Converter.OutputFolder);
            Process.Start("explorer.exe", selectedFile == null
                ? Converter.Quote(Converter.OutputFolder)
                : "/select," + Converter.Quote(selectedFile));
        }
        catch (Exception error)
        {
            MessageBox.Show(this, error.Message, "Проводник", MessageBoxButtons.OK, MessageBoxIcon.Warning);
        }
    }

    protected override void OnFormClosing(FormClosingEventArgs args)
    {
        base.OnFormClosing(args);
        if (busy && args.CloseReason == CloseReason.UserClosing)
        {
            args.Cancel = true;
            MessageBox.Show(this, "Дождитесь завершения преобразования.", Text);
        }
    }
}
