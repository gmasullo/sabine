"""
 *sabine*

 About.

   First, sabine is a programming language. Nope, sorry, it is my attempt to 
   create a programming language: most of choices taken in designing it and implementing it
   are due to me having fun.

   This is the first version of the sabine compiler, it is written in python.  When I started in writing this compiler, I tried
   to keep in mind the following things:

    - I wanted a compiled language, object oriented, funny to use (as I'm having fun in using python to create it),
      with a syntax c-like. And furthermore, I wanted to be able to rewrite the compiler in sabine itself.
    - I would had like to write by myself everything (parser, compiler, linker, standard library) so to have a complete
      toolchain, without any dependencsye. But just before starting, I understood that maybe I could have had a little help from other 
      tools and I decided to proceed using somekind of iterations:
        # in the first iteration, I was allowed to use:
            - python: parser and compiler (to llvm IR);
            - llvm: from IR to object code
            - ld: the linker
            - c: for the standard library.
        # ...

    What you have now in your hands is this first iteration.

"""
__version__ = "0.0.3-a1"

 

