const fs = require('fs');
const path = require('path');
const vscode = require('vscode');

function getExecutable(context) {
    const configured = vscode.workspace
        .getConfiguration('codice')
        .get('executablePath', '')
        .trim();

    if (configured) {
        return configured;
    }

    const bundledName = process.platform === 'win32' ? 'codice.exe' : 'codice';
    const bundledPath = context.asAbsolutePath(path.join('runtime', bundledName));
    if (fs.existsSync(bundledPath)) {
        return bundledPath;
    }

    return bundledName;
}

async function getActiveCodiceFile() {
    const editor = vscode.window.activeTextEditor;
    if (!editor || editor.document.languageId !== 'codice') {
        await vscode.window.showErrorMessage('Abre un archivo .codice para usar este comando.');
        return undefined;
    }

    if (editor.document.isDirty && !(await editor.document.save())) {
        return undefined;
    }

    return editor.document.uri.fsPath;
}

async function runFile(context, analyze) {
    const filePath = await getActiveCodiceFile();
    if (!filePath) {
        return;
    }

    const executable = getExecutable(context);
    const args = analyze ? ['--analizar', filePath] : [filePath];
    const action = analyze ? 'Analizar' : 'Ejecutar';
    const task = new vscode.Task(
        { type: 'process' },
        vscode.TaskScope.Global,
        `${action} ${path.basename(filePath)}`,
        'Códice',
        new vscode.ProcessExecution(executable, args, {
            cwd: path.dirname(filePath)
        })
    );

    task.presentationOptions = {
        reveal: vscode.TaskRevealKind.Always,
        panel: vscode.TaskPanelKind.Shared,
        focus: true
    };

    await vscode.tasks.executeTask(task);
}

async function openExample(context) {
    const examplesPath = context.asAbsolutePath(path.join('runtime', 'ejemplos'));
    if (!fs.existsSync(examplesPath)) {
        await vscode.window.showErrorMessage('No se encontraron los ejemplos incluidos de Códice.');
        return;
    }

    const examples = fs.readdirSync(examplesPath)
        .filter((name) => name.toLowerCase().endsWith('.codice'))
        .sort()
        .map((name) => ({
            label: name,
            path: path.join(examplesPath, name)
        }));

    if (examples.length === 0) {
        await vscode.window.showErrorMessage('La instalación no contiene archivos de ejemplo.');
        return;
    }

    const selected = await vscode.window.showQuickPick(examples, {
        placeHolder: 'Selecciona un ejemplo de Códice'
    });
    if (!selected) {
        return;
    }

    const document = await vscode.workspace.openTextDocument(selected.path);
    await vscode.window.showTextDocument(document);
}

function activate(context) {
    context.subscriptions.push(
        vscode.commands.registerCommand('codice.runFile', () => runFile(context, false)),
        vscode.commands.registerCommand('codice.analyzeFile', () => runFile(context, true)),
        vscode.commands.registerCommand('codice.openExample', () => openExample(context))
    );
}

function deactivate() {}

module.exports = {
    activate,
    deactivate
};
