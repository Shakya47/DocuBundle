"""Git repository handling"""
import os
from git import Repo, RemoteProgress
from tqdm import tqdm


class CloneProgress(RemoteProgress):
    """Progress bar for git clone operations"""
    
    def __init__(self):
        super().__init__()
        self.pbar = tqdm()
    
    def update(self, op_code, cur_count, max_count=None, message=''):
        if max_count is not None:
            self.pbar.total = max_count
        self.pbar.update(cur_count - self.pbar.n)
    
    def finalize(self):
        self.pbar.close()


class GitHandler:
    """Handles git repository operations"""
    
    @staticmethod
    def clone_repo(repo_url, branch, docs_dir, repo_dir):
        """Clone a specific directory of a repository/branch using sparse checkout"""
        if not os.path.isdir(repo_dir):
            os.makedirs(repo_dir, exist_ok=True)
            print("Cloning repository...")
            repo = Repo.init(repo_dir)
            with repo.config_writer() as git_config:
                git_config.set_value("core", "sparseCheckout", "true")
            
            # Define sparse checkout settings
            sparse_checkout_path = os.path.join(repo_dir, ".git/info/sparse-checkout")
            with open(sparse_checkout_path, "w") as sparse_checkout_file:
                sparse_checkout_file.write(f"/{docs_dir}\n")
            
            # Pull the specific directory from the repository
            origin = repo.create_remote("origin", repo_url)
            origin.fetch(progress=CloneProgress())
            repo.git.checkout(branch)
            print("Repository cloned.")
        else:
            print("Repository already exists. Updating...")
            repo = Repo(repo_dir)
            origin = repo.remotes.origin
            origin.fetch(progress=CloneProgress())
            repo.git.checkout(branch)
            origin.pull(progress=CloneProgress())
            print("Repository updated.")

