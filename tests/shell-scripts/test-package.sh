#!/bin/sh

package_folder="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"/../..
package_full_filename=$package_folder/dist/sabine-$(python -m sabine).tar.gz

target_folder=/tmp/$$.test.dir
env_name=sabine.venv
repo_url=https://test.pypi.org/simple/ 
test_grammar_filename=$target_folder/grammar.sg

if [ ! -f $package_full_filename ] ; then
  make package
  if [ ! -f $package_full_filename ] ; then
    echo "Error creating package ($package_full_filename)"
    exit 1
  fi
fi



echo "Creating virtual in $target_folder"
mkdir -p $target_folder
cd $target_folder && python -m venv $env_name

echo "Activating env"
cd $env_name
source bin/activate

#echo "Installing sabine from $repo_url"
#pip install -i $repo_url sabine
echo "Installing sabine from $package_full_filename"
pip install $package_full_filename


echo "Creating test grammar and running sabine on it"
echo "input : \"hello\" ;" > $test_grammar_filename

python -m sabine.BanksGenerator $test_grammar_filename  -o fufo
result=$?

if [ $result == 0 ] ; then
	echo "✅✅✅✅✅✅✅✅✅✅✅"
  echo "✅✅✅          ✅✅✅"
  echo "✅✅✅          ✅✅✅"
  echo "✅✅✅ All good ✅✅✅"
  echo "✅✅✅          ✅✅✅"
  echo "✅✅✅          ✅✅✅"
  echo "✅✅✅✅✅✅✅✅✅✅✅"
else
  echo "🔴🔴🔴🔴🔴🔴🔴🔴🔴🔴🔴"
  echo "🔴🔴🔴          🔴🔴🔴"
  echo "🔴🔴🔴          🔴🔴🔴"
  echo "🔴🔴🔴 Failure! 🔴🔴🔴"
  echo "🔴🔴🔴          🔴🔴🔴"
  echo "🔴🔴🔴          🔴🔴🔴"
  echo "🔴🔴🔴🔴🔴🔴🔴🔴🔴🔴🔴"
fi


echo "Deactivating and removing env"
deactivate
cd /tmp && rm -rf "$target_folder"







